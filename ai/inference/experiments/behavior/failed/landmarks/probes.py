"""Record two-candidate decisions for the word and context Collection test."""

from __future__ import annotations

import argparse
import json
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.words import FRESH, WORDS
from ai.inference.experiments.behavior.failed.landmarks.choices import survey
from ai.inference.experiments.behavior.failed.senses.ablate import TOPIC
from ai.inference.experiments.behavior.failed.senses.context import cases
from ai.inference.experiments.behavior.failed.senses.triple import CUES
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.experiment import checkpoint

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from torch import nn

TOPICS = tuple(cue for pair in CUES for cue in pair)
ANCHORS = (
    "bank",
    "word",
    "item",
    "bat",
    "river",
    "money",
    "water",
    "loan",
    "account",
    "stream",
    "payments",
    "union",
    "lake",
    *WORDS,
    *FRESH,
)
PHRASE = (
    'In the phrase "{cue} {word}", the last word is most similar to',
    'In the phrase "{cue} {word}", the last word is closer in meaning to',
)
PAIRS = {
    "bank": ("lender", "shore"),
    "train": ("rail", "teach"),
    "orange": ("apple", "red"),
    "chair": ("seat", "president"),
    "star": ("sun", "actor"),
    "bat": ("animal", "ball"),
}


def reader(
    model: nn.Module,
    encode: Callable[[str], list[int]],
    anchors: tuple[str, ...],
    options: tuple[str, str],
    prompts: list[str],
) -> Callable[[int, int], float]:
    """Vary one token and compare the same two next tokens without sampling."""
    (p,), (q,) = [encode(" " + w) for w in options]
    if p == q:
        raise ValueError("The continuations must differ")

    def gap(i: int, j: int) -> float:
        pre, post = prompts[i].split("{word}")
        before, after = encode(pre.rstrip(" ")), encode(post)
        (a,) = encode(" " + anchors[j])
        text = prompts[i].format(word=anchors[j])
        ids = encode(text)
        if ids != [*before, a, *after]:
            raise ValueError("The prompt must change at exactly one token")
        for word, index in zip(options, (p, q), strict=True):
            if encode(text + " " + word) != [*ids, index]:
                raise ValueError("Expected a single-token completion")
        logits = model(torch.tensor([ids]), use_cache=False, logits_to_keep=1).logits[
            (0, -1)
        ]
        if not logits.isfinite().all():
            raise ValueError("Nonfinite logit")
        return float(logits[p].double() - logits[q].double())

    return gap


def measure(
    n: int, m: int, gap: Callable[[int, int], float], *, adaptive: bool
) -> dict[str, object]:
    """Leave a null for every prompt that did not run through the network."""
    if not adaptive:
        return {"gaps": [[gap(i, j) for j in range(m)] for i in range(n)]}
    observed: list[list[float | None]] = [[None] * m for _ in range(n)]

    def ask(i: int, j: int) -> int:
        value = gap(i, j)
        observed[i][j] = value
        return (value > 0) - (value < 0)

    filled = survey(n, m, ask)
    return {"observed": observed, "choices": filled}


def designs(
    *, phrases: bool
) -> Iterator[tuple[str, tuple[str, ...], tuple[str, str], list[str]]]:
    """Keep each wording, set of prompts and pair of alternatives separate."""
    for i, form in enumerate(TOPIC[:2]):
        yield (
            f"topics{i}",
            ANCHORS,
            PAIRS["bank"],
            [form.replace("{cue}", c) for c in TOPICS],
        )
    if phrases:
        old, new = cases(), cases("held_out.csv")
        for token, options in PAIRS.items():
            for i, form in enumerate(PHRASE):
                prompts = [form.replace("{cue}", c) for _, c in old[token] + new[token]]
                yield f"{token}{i}", (token, "word", "item"), options, prompts


@torch.inference_mode()
def experiment(
    directory: Path, dtype: torch.dtype, *, phrases: bool, adaptive: bool
) -> None:
    """Print the logit gaps as JSON, one complete comparison table per line."""
    if directory.name == "pythia":
        verify_files(directory)
    else:
        checkpoint(directory)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(directory / "tokenizer.json")
    )
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            directory, local_files_only=True, dtype=dtype, attn_implementation="sdpa"
        )
        .eval()
    )

    def encode(text: str) -> list[int]:
        ids: list[int] = tokenizer.encode(text, add_special_tokens=False).ids
        return ids

    for name, anchors, options, prompts in designs(phrases=phrases):
        gap = reader(model, encode, anchors, options, prompts)
        result = measure(len(prompts), len(anchors), gap, adaptive=adaptive)
        print(
            json.dumps(
                {
                    "name": name,
                    "words": anchors,
                    "options": options,
                    "prompts": prompts,
                    **result,
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--phrases", action="store_true")
    parser.add_argument("--float64", action="store_true")
    parser.add_argument(
        "--survey",
        action="store_true",
        help="Infer unasked decisions assuming fixed Collection members",
    )
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(
        args.directory,
        torch.float64 if args.float64 else torch.float32,
        phrases=args.phrases,
        adaptive=args.survey,
    )
