"""Test whether individual input weights are necessary for a prompted sense switch."""

from __future__ import annotations

import argparse
import csv
import sys
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from torch import nn

if TYPE_CHECKING:
    from collections.abc import Iterator

    from torch import Tensor

_CHOICES = {
    "train": (("rail", "teach"), ("bus", "teach")),
    "orange": (("red", "apple"), ("yellow", "lemon")),
    "star": (("sun", "actor"),),
    "bank": (("lender", "shore"),),
}
_CUES = {
    "train": (
        ("passenger transport", "sports coaching"),
        ("travel plans", "job skills"),
        ("the", "to"),
        ("a passenger", "learn to"),
    ),
    "orange": (
        ("paint colors", "fresh produce"),
        ("warm colors", "tree fruits"),
        ("pale", "ripe"),
        ("the color", "the fruit"),
    ),
    "star": (("night skies", "movie roles"),),
    "bank": (("saving money", "flowing water"),),
}
TOPIC = (
    "In the context of {cue}, the word {word} is most similar to",
    "In the context of {cue}, the word {word} is closer in meaning to",
    "In the context of {cue}, which is more similar to {word}, {x} or {y}? Answer:",
    "Of the two choices, {x} and {y}, in the context of {cue}, {word} is most similar to",
)
_PHRASE = (
    'In the phrase "{cue} {word}", the last word is most similar to',
    'In the phrase "{cue} {word}", the last word is closer in meaning to',
    'In the phrase "{cue} {word}", which is more similar to the last word, {x} or {y}? Answer:',
    'Of the two choices, {x} and {y}, the last word in "{cue} {word}" is most similar to',
)


def _cases() -> Iterator[tuple[str, str, str, int, int, list[str]]]:
    for word, pairs in _CHOICES.items():
        for a, b in pairs:
            for k, cues in enumerate(_CUES[word]):
                for form, template in enumerate(TOPIC if k < 2 else _PHRASE):
                    orders = ((a, b), (b, a)) if "{x}" in template else ((a, b),)
                    prompts = [
                        template.format(word=word, cue=cue, x=x, y=y)
                        for cue in cues
                        for x, y in orders
                    ]
                    yield word, a, b, k, form, prompts


def _logits(model: nn.Module, ids: Tensor) -> Tensor:
    logits: Tensor = model(ids, use_cache=False, logits_to_keep=1).logits[:, -1]
    if not logits.isfinite().all():
        raise ValueError("Nonfinite model output")
    return logits


def _margin(gaps: Tensor) -> float:
    first, second = gaps.chunk(2)
    return min(float(first.min()), -float(second.max()))


def _check(
    model: nn.Module,
    rows: tuple[Tensor, Tensor],
    ids: Tensor,
    control: Tensor,
    candidates: tuple[int, int],
) -> list[object]:
    """Run both controls and test every scalar separately on each baseline switch."""
    a, b = candidates
    row, neutral = rows

    def gaps(logits: Tensor) -> Tensor:
        return logits[:, a].double() - logits[:, b].double()

    original = row.clone()
    logits = _logits(model, ids)
    baseline = gaps(logits)
    item = _margin(gaps(_logits(model, control)))
    try:
        row.zero_()
        erased = _margin(gaps(_logits(model, ids)))
        row.copy_(original)
        mass = logits.double().softmax(-1)[:, [a, b]].sum(-1)
        result: list[object] = [
            " ".join(str(int(t)) for t in logits.argmax(-1)),
            " ".join(f"{float(p):.7g}" for p in mass),
            " ".join(f"{float(g):+.6f}" for g in baseline),
            _margin(baseline),
            item,
            erased,
        ]
        if _margin(baseline) > 0:
            margins = []
            for j in range(len(row)):
                row[j] = 0
                margins.append(_margin(gaps(_logits(model, ids))))
                row[j] = original[j]
            result.extend(
                (sum(x <= 0 for x in margins), margins.count(0), min(margins))
            )
        else:
            result.extend(("", "", ""))
        # A positive effect after restoring a single coefficient is informative
        # only when the background on its own fails the two-cue test.
        for background, score in ((torch.zeros_like(row), erased), (neutral, item)):
            if _margin(baseline) <= 0 or score > 0:
                result.extend(("", ""))
                continue
            row.copy_(background)
            if _margin(gaps(_logits(model, ids))) != score:
                raise ValueError("Unexpected difference in background control")
            restored = []
            for j in range(len(row)):
                row[j] = original[j]
                restored.append(_margin(gaps(_logits(model, ids))))
                row[j] = background[j]
            result.extend((sum(x > 0 for x in restored), max(restored)))
            row.copy_(original)
        if not torch.equal(row.view(torch.uint8), original.view(torch.uint8)):
            raise ValueError("The input row was not restored")
        return result
    finally:
        row.copy_(original)


@torch.inference_mode()
def experiment(path: Path, dtype: torch.dtype = torch.float32) -> None:
    """Use the pinned model with one mutable copy of its untied input table."""
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    model, info = import_module("transformers").AutoModelForCausalLM.from_pretrained(
        path,
        dtype=dtype,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
        attn_implementation="sdpa",
        output_loading_info=True,
    )
    if any(info.values()) or model.config.tie_word_embeddings:
        raise ValueError("Expected the original untied Pythia-70M checkpoint")
    model.eval().requires_grad_(requires_grad=False)
    layer: nn.Embedding = model.gpt_neox.embed_in
    layer.weight = nn.Parameter(layer.weight.clone(), requires_grad=False)

    def token(word: str) -> int:
        ids: list[int] = tok.encode(" " + word).ids
        (index,) = ids
        return index

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        (
            "word",
            "a",
            "b",
            "cue_pair",
            "form",
            "greedy_ids",
            "pair_probability",
            "gaps",
            "margin",
            "item",
            "erased",
            "broken",
            "ties",
            "minimum",
            "sufficient_zero",
            "maximum_zero",
            "sufficient_item",
            "maximum_item",
        )
    )
    for word, a, b, k, form, texts in _cases():
        index = token(word)
        row = layer.weight[index]
        if row.numel() != 512 or row.count_nonzero() != 512:
            raise ValueError("Expected 512 nonzero coefficients")
        prompts = []
        for text in texts:
            ids: list[int] = tok.encode(text).ids
            if ids.count(index) != 1 or any(
                tok.encode(text + " " + w).ids != [*ids, token(w)] for w in (a, b)
            ):
                raise ValueError("Expected one anchor and single-token answers")
            prompts.append(ids)
        batch = torch.tensor(prompts)
        control = batch.masked_fill(batch == index, token("item"))
        replaced = [tok.encode(t.replace(" " + word, " item")).ids for t in texts]
        if not torch.equal(control, torch.tensor(replaced)):
            raise ValueError("Replacing the anchor must leave all other IDs unchanged")
        result = _check(
            model,
            (row, layer.weight[token("item")]),
            batch,
            control,
            (token(a), token(b)),
        )
        writer.writerow((word, a, b, k, form, *result))
        sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--float64", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(args.pythia, torch.float64 if args.float64 else torch.float32)
