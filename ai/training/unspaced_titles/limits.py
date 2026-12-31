"""Separate the effect of allowing a marker inside a unit from the search range."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.boundaries.run import LIMIT, Boundary, Positions
from ai.training.unspaced_titles.compare import compare
from ai.training.unspaced_titles.run import OUT, SOURCE, inside, sample
from ai.training.unspaced_titles.score import letters, predictions

if TYPE_CHECKING:
    from ai.training.unspaced_titles.score import Table


def within(words: list[str], rule: Boundary, *, whole_first: bool) -> str:
    """Keep the inferred opener and sixteenth-unit limit, relaxing marker positions."""
    if not words:
        return ""
    body = words[rule.begin(words) :]
    stream = "".join(body)
    start = len(body[0]) if whole_first else 1
    last = sum(map(len, body[:LIMIT]))
    ends = (stream.find(marker, start) for marker in rule.markers)
    size = min((p for p in ends if 0 <= p <= last), default=0)
    return inside(body, 0, size)


def check(split: str, rule: Boundary) -> None:
    """Use the same interior spacing for raw markers learned from fixed triples."""
    methods: Table = defaultdict(Counter)
    with (
        (SOURCE / f"{split}.txt").open(encoding="ascii") as rows,
        (OUT / f"{split}.seen.tsv").open(encoding="ascii") as labels,
    ):
        stream = zip(
            rows,
            predictions(split, "inferred"),
            predictions(split, "bare"),
            labels,
            strict=True,
        )
        for line, trial, bare, label in stream:
            words = line.lower().split()
            raw = "".join(words)
            offset = len(rule.opener) if raw.startswith(rule.opener) else 0
            triple = bare["chunk3x4"]
            inserted = inside(words, offset, len(triple))
            if letters(inserted) != triple:
                raise ValueError("Different opener for the three-letter comparison")
            answers = {
                "raw": trial["raw"],
                "triple": inserted,
                "bounded": within(words, rule, whole_first=False),
                "whole first": within(words, rule, whole_first=True),
            }
            compare(methods, answers, label)
    for key, counts in methods.items():
        print(split, key, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    args = parser.parse_args()
    discovered = Boundary.from_table(Positions.observe(sample(SOURCE / "train.txt")))
    for partition in args.splits:
        check(partition, discovered)
