"""Validate one blinded packet and its judgments without consulting other packets."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import NamedTuple


class Mark(NamedTuple):
    """Keep the reader's assessment and the first word of a referent separately."""

    grade: str
    begin: int


def parse(text: str, ratings: str) -> list[Mark]:
    """Check exact line identifiers, grades and applicable positions."""
    judged = []
    for task, answer in zip(text.splitlines(), ratings.splitlines(), strict=True):
        i, visible, continuation = task.split("\t")
        j, grade, pos = answer.split("\t")
        w, _, c = continuation.partition(" ")
        limit = 0
        if (
            c == ")"
            and w.isascii()
            and w.isalpha()
            and w.isupper()
            and 2 <= len(w) <= 7
        ):
            limit = len(visible.split()) - 1
        if (
            i != j
            or len(grade) != 1
            or grade not in "AMBX"
            or not 0 <= int(pos) <= limit
        ):
            raise ValueError(f"Check line {i}, valid positions are 0 to {limit}")
        judged.append(Mark(grade, int(pos)))
    return judged


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    path = parser.parse_args().packet
    results = parse(
        path.read_text(encoding="utf-8"),
        path.with_suffix(".ratings").read_text(encoding="utf-8"),
    )
    print("valid", len(results))
