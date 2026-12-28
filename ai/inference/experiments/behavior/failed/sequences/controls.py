"""Compare the proposed sequence relation with two distinct model measurements."""

from __future__ import annotations

import argparse
from itertools import permutations
from math import isclose
from pathlib import Path

import torch
from ai.inference.experiments.behavior.failed.sequences.gain import Question
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.order import Span
from ai.inference.experiments.behavior.failed.sequences.texts import FOX

THE = Span(0, 1)
QUICK = Span(1, 2)
BROWN = Span(2, 3)
PAIR = Span(1, 3)
END = Span(3, 4)


def sequence(reader: Reader, carrier: str) -> tuple[int, int, int]:
    """Hold fixed any carrier before each suffix. Check the unscored final word."""
    plain = Question(reader.measure(FOX, carrier), THE, END)
    extended = Question(reader.measure(FOX + " jumped", carrier), THE, END)
    anchors = (QUICK, BROWN, PAIR)
    for x in anchors:
        if plain.ask(x) != extended.ask(x):
            raise AssertionError("Adding a future word changed a previous choice")
    return plain.ask(QUICK), plain.ask(BROWN), plain.ask(PAIR)


def interaction(reader: Reader) -> None:
    """Instead of adding the earlier word before the gap, remove it in the full text."""
    prior, words = reader.words(FOX)

    def fox(*kept: int) -> float:
        history = prior + [x for i in kept for x in words[i]]
        return reader.likelihoods(history, [words[3]])[0]

    fq, fb, fqb, base = fox(0, 1), fox(0, 2), fox(0, 1, 2), fox(0)
    table = reader.measure(FOX)
    left = [table.gain(THE, x) / table.scale for x in (QUICK, BROWN, PAIR)]
    right = [fqb - fb, fqb - fq, fqb - base]
    joint = fqb + base - fq - fb
    delta = [x - y for x, y in zip(left, right, strict=True)]
    if not isclose(delta[0] + delta[1] + joint, delta[2], abs_tol=1e-10):
        raise AssertionError("Unexpected interaction term")
    print(
        "deletion (quick, brown, both)",
        "the",
        *left,
        "fox",
        *right,
        "interaction",
        joint,
    )


def completions(reader: Reader, *, start: bool) -> None:
    """Ask the model itself to choose a continuation in each fixed prefix."""
    (fox,) = reader.encode(" fox")
    (dog,) = reader.encode(" dog")
    print("start token", start)
    for text in ("the quick", "the brown", FOX.removesuffix(" fox"), "the brown quick"):
        prefix = [reader.bos] if start else []
        scores = reader.next_scores(prefix + reader.encode(text))
        print(
            text,
            "fox vs dog",
            float(scores[fox] - scores[dog]),
            "P(fox)",
            float(scores.softmax(-1)[fox]),
        )


def swap(reader: Reader, carrier: str) -> None:
    """Keep the outer words and positions fixed while exchanging the two inner words."""
    chosen = {}
    nearer = agreed = 0
    for words in permutations(FOX.split()):
        table = reader.measure(" ".join(words), carrier)
        q = Question(table, THE, END)
        first, second, both = q.ask(QUICK), q.ask(BROWN), q.ask(PAIR)
        nearer += (first == 1) + (second == -1)
        agreed += first == second
        if first == second and first != both:
            raise AssertionError("Agreement failed")
        chosen[words] = both
    flips = sum(
        chosen[(a, b, c, d)] * chosen[(a, c, b, d)] < 0
        for a, b, c, d in chosen
        if b < c
    )
    print(
        "permutations",
        repr(carrier),
        "nearer/48",
        nearer,
        "agree/24",
        agreed,
        "changed pairs/12",
        flips,
    )


def controls(path: Path, dtype: torch.dtype) -> None:
    """Run the same probes on each checkpoint."""
    reader = Reader.load(path, dtype)
    print(path.name, dtype, flush=True)
    for carrier in ("", "I saw", "Yesterday", "Once upon a time,"):
        print("carrier", repr(carrier), sequence(reader, carrier))
    interaction(reader)
    for start in (False, True):
        completions(reader, start=start)
    for carrier in ("", "I saw"):
        swap(reader, carrier)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--float64", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    for directory in args.directories:
        controls(directory, torch.float64 if args.float64 else torch.float32)
