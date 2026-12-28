"""Test whether lender and shore force a sense switch at bank."""

from __future__ import annotations

import argparse
from importlib import import_module
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.analyze import possible
from ai.inference.experiments.behavior.failed.senses.ablate import TOPIC
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from torch import nn

if TYPE_CHECKING:
    from collections.abc import Callable

    from torch import Tensor

CUES = (
    ("saving money", "flowing water"),
    ("taking out a loan", "walking beside a river"),
    ("a deposit account", "a muddy stream"),
    ("monthly mortgage payments", "erosion by the river"),
    ("a credit union", "the edge of a lake"),
)
TARGET = ("bank", "lender", "shore")
PAIR = (90, 253)


def _search(
    model: nn.Module,
    layer: nn.Embedding,
    encode: Callable[[str], list[int]],
    ids: tuple[int, int, int],
) -> None:
    """Repeat the exploratory search on just the first four bank prompts."""
    bank, lender, shore = ids

    def worst(rows: Tensor) -> Tensor:
        margins = []
        for template in TOPIC[:2]:
            for sign, cue in zip((1, -1), CUES[0], strict=True):
                sequence = encode(template.format(cue=cue, word="bank"))
                if sequence.count(bank) != 1:
                    raise ValueError("Expected exactly one occurrence")
                initial: Tensor = layer(torch.tensor(sequence))
                gaps = []
                for batch in torch.split(rows, 48):
                    inputs = initial.repeat(len(batch), 1, 1)
                    inputs[:, sequence.index(bank)] = batch
                    logits: Tensor = model(
                        inputs_embeds=inputs, use_cache=False, logits_to_keep=1
                    ).logits[:, -1]
                    gaps.append(sign * (logits[:, lender] - logits[:, shore]))
                margins.append(torch.cat(gaps))
        return torch.stack(margins).amin(0)

    singles = torch.diag(layer.weight[bank])
    order = worst(singles).argsort(descending=True)
    pairs = list(combinations(map(int, order[:24]), 2))
    scores = worst(singles[torch.tensor(pairs)].sum(1))
    print(
        "Pairs passing, tested and best",
        int((scores > 0).sum()),
        len(pairs),
        pairs[int(scores.argmax())],
    )


def deductions(gap: float, left: str, right: str) -> str:
    """Omit one answer at a time and identify the anchors forced by the other two."""
    a, b, c = TARGET
    choices = {a: b if gap > 0 else c, b: left, c: right}
    inferred = []
    for anchor in TARGET:
        p, q = (t for t in TARGET if t != anchor)
        options = possible((anchor, p, q), choices[p], choices[q])
        if choices[anchor] not in options:
            return "inconsistent"
        if len(options) == 1:
            inferred.append(anchor)
    return ",".join(inferred)


def _singles(row: Tensor, test: Callable[[], float]) -> None:
    """Check whether any one retained coefficient suffices for one necessary answer."""
    original = row.clone()
    try:
        row.zero_()
        results = []
        for j in range(len(original)):
            row[j] = original[j]
            results.append(test())
            row[j] = 0
        print(
            "Individual lender wins and largest logit gap",
            sum(x > 0 for x in results),
            max(results),
        )
    finally:
        row.copy_(original)


@torch.inference_mode()
def experiment(
    path: Path, dtype: torch.dtype, *, check_minimum: bool, search: bool = False
) -> None:
    """Test the conditional deduction on the actual untied model, without sampling."""
    verify_files(path)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path, local_files_only=True, dtype=dtype, attn_implementation="sdpa"
        )
        .eval()
    )
    layer: nn.Embedding = model.get_input_embeddings()
    if (
        model.config.tie_word_embeddings
        or layer.weight.data_ptr() == model.get_output_embeddings().weight.data_ptr()
    ):
        raise ValueError(
            "A change in the target's input row must not change the readout"
        )
    layer.weight = nn.Parameter(layer.weight.clone(), requires_grad=False)

    def token(word: str) -> int:
        ids: list[int] = tokenizer.encode(" " + word).ids
        (i,) = ids
        return i

    if search:
        _search(
            model,
            layer,
            lambda text: tokenizer.encode(text).ids,
            (token("bank"), token("lender"), token("shore")),
        )
    row = layer.weight[token("bank")]
    original = row.clone()
    single = torch.diag(original)[list(PAIR)]
    conditions = [
        original,
        torch.zeros_like(row),
        single[0],
        single[1],
        single.sum(dim=0),
        layer.weight[token("item")],
    ]

    def margin(text: str, first: str, second: str, *, target: bool) -> float:
        ids: list[int] = tokenizer.encode(text).ids
        if ids.count(token("bank")) != int(target):
            raise ValueError("The target may occur only at its own anchor")
        for word in (first, second):
            if tokenizer.encode(text + " " + word).ids != [*ids, token(word)]:
                raise ValueError("Expected a single-token completion")
        logits: Tensor = model(
            torch.tensor([ids]), use_cache=False, logits_to_keep=1
        ).logits[(0, -1)]
        gap = float(logits[token(first)].double() - logits[token(second)].double())
        if not gap or not logits.isfinite().all():
            raise ValueError(
                "This test requires finite logits with a strict preference"
            )
        return gap

    if check_minimum:
        _singles(
            row,
            lambda: margin(
                TOPIC[1].format(cue=CUES[0][0], word="bank"),
                "lender",
                "shore",
                target=True,
            ),
        )
    print(
        "cue form lender shore forced_bank inferred_anchor lender_minus_shore_for_full_zero_90_253_both_item"
    )
    for cues in CUES:
        for cue in cues:
            for form, template in enumerate(TOPIC[:2]):
                prompts = {w: template.format(cue=cue, word=w) for w in TARGET}

                # The two premises contain no bank input. Its readout stays fixed.
                left = margin(prompts["lender"], "bank", "shore", target=False)
                right = margin(prompts["shore"], "bank", "lender", target=False)
                b = "bank" if left > 0 else "shore"
                c = "bank" if right > 0 else "lender"
                allowed = possible(TARGET, b, c)
                forced = allowed[0] if len(allowed) == 1 else "open"

                gaps = []
                try:
                    for replacement in conditions:
                        row.copy_(replacement)
                        gaps.append(
                            margin(prompts["bank"], "lender", "shore", target=True)
                        )
                finally:
                    row.copy_(original)
                print(
                    cue,
                    form,
                    b,
                    c,
                    forced,
                    deductions(gaps[0], b, c),
                    *[f"{gap:+.6f}" for gap in gaps],
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--float64", action="store_true")
    parser.add_argument("--check-minimum", action="store_true")
    parser.add_argument("--search", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(
        args.pythia,
        torch.float64 if args.float64 else torch.float32,
        check_minimum=args.check_minimum,
        search=args.search,
    )
