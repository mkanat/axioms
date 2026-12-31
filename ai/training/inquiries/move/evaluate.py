"""Check all twenty writers on the common questions after sealing the answers."""

from __future__ import annotations

import argparse

from ai.training.inquiries.data import SPLITS
from ai.training.inquiries.move.live import WORK
from ai.training.inquiries.score import evaluate

PAIRS = (
    *(
        ("cross", m)
        for m in (
            "same",
            "changed",
            "flipped",
            "ignored",
            "mirror",
            "positions",
            "literal",
            "before",
            "after",
        )
    ),
    ("cross", "shuffle"),
    ("stretch", "cross"),
    ("balanced", "balanced_flipped"),
    ("last", "last_flipped"),
    ("unique", "unique_flipped"),
    ("unique_last", "unique_last_flipped"),
    ("balanced", "last"),
    ("unique", "unique_last"),
)


def run(split: str) -> None:
    """Use exactly the same measurements and article grouping as the other writers."""
    evaluate(WORK / split, split, PAIRS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    run(parser.parse_args().split)
