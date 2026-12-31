"""Replay the interval methods in the opposite direction before opening references."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.revisions.locations.construct import prepare, verify
from ai.training.revisions.locations.construct import write as original
from ai.training.revisions.locations.construct.observations import grade
from ai.training.revisions.locations.construct.text import write

if TYPE_CHECKING:
    from collections.abc import Iterator

CHECKS = ("whole", "text", "embedded", "ends", "gap")
BASE = grade.BASE.parent / "text"


def reversed_inputs(question: str, saved: str) -> bool:
    """Recompute both the original alignment and the supplement from End."""
    x, y = original.inputs(question)
    a, b = x[::-1], y[::-1]
    reply = original.predict(a, b)
    other = write.predict(a, b, reply, set())
    signal = write.read(saved)
    if len(other.windows) != len(signal.windows):
        raise ValueError("Different numbers of ambiguous intervals")
    forward, backward = signal.choices(), other.choices()
    for name in CHECKS:
        direct = verify.render(y, forward[name])
        reverse = verify.render(b, backward[name])
        if direct != reverse[::-1]:
            raise ValueError(f"Inconsistent reversal for {name}")
    return bool(signal.windows)


def panel(split: str, case: str, output: Iterator[str]) -> tuple[int, int]:
    """Use only the earlier and visible integer arrays."""
    n = many = 0
    with (prepare.base(split, case) / "requests").open(encoding="ascii") as stream:
        for line in stream:
            many += reversed_inputs(line, next(output))
            n += 1
    return n, many


def run(split: str) -> None:
    """Report one row per presentation after checking every answer."""
    work = BASE / split
    with (work / "outputs").open(encoding="ascii") as source:
        values = [(case, *panel(split, case, source)) for case in grade.PRESENTATIONS]
        if next(source, None):
            raise ValueError("Trailing results")
    with (work / "reversed.tsv").open("w", encoding="ascii") as destination:
        print(
            "case", "reversed", "multiple_paths", "methods", sep="\t", file=destination
        )
        for row in values:
            print(*row, len(CHECKS), sep="\t", file=destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
