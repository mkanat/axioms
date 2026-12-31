"""Repeat the local Mobility experiment on a larger corpus in bounded memory."""

from __future__ import annotations

import argparse
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.mobility.run import HEADER, Results, cases, complete, growth

if TYPE_CHECKING:
    from collections.abc import Iterable

RADII = (1, 2, 4)
type Question = tuple[list[tuple[str, int]], str]


class Projection:
    """Stream the same matrix, keeping just the columns needed by the queries."""

    def __init__(self, origins: Iterable[tuple[str, int]]):
        """Allocate one growing bitmap per requested Mass and signed distance."""
        self.columns: dict[str, dict[int, bytearray]] = {}
        for word, d in origins:
            self.columns.setdefault(word, {})[d] = bytearray()
        self.bits: dict[str, int] = {}
        self.tokens = 0

    def observe(self, row: list[str]) -> None:
        """Record every alphabetic candidate at the requested offsets."""
        self.tokens += len(row)
        ids = [
            self.bits.setdefault(word, len(self.bits)) if word.isalpha() else -1
            for word in row
        ]
        for j, word in enumerate(row):
            if word in self.columns:
                for d, column in self.columns[word].items():
                    if 0 <= j + d < len(row) and (bit := ids[j + d]) >= 0:
                        byte = bit // 8
                        if byte >= len(column):
                            column.extend(bytes(byte + 1 - len(column)))
                        column[byte] |= 1 << (bit % 8)

    def at(self, word: str, d: int) -> int:
        """Read one column in the same representation as the small experiment."""
        return int.from_bytes(self.columns[word][d], "little")


def question(row: list[str], blank: int, target: str) -> Question:
    """Take local origins from the visible tokens and keep the answer separate."""
    origins = [
        (word, blank - i)
        for i, word in enumerate(row)
        if 0 < abs(blank - i) <= max(RADII)
    ]
    return origins, target


def score(
    matrix: Projection, questions: list[Question], initial: int
) -> tuple[dict[str, Results], int]:
    """Score the fixed masks for each radius on this training subset."""
    scores = {r: Results() for r in RADII}
    fixed = Results()
    unseen = 0
    for origins, target in questions:
        signed = {d: matrix.at(word, d) for word, d in origins}
        unseen += target not in matrix.bits
        original = 1 << matrix.bits[target] if target in matrix.bits else 0
        for radius, result in scores.items():
            columns = [v for d, v in signed.items() if abs(d) <= radius]
            strict, best = complete(columns)
            result.add(columns, strict, best, original)
        # With the original candidate vocabulary, only the observations grow.
        restricted = [signed[1] & initial, signed[-1] & initial]
        strict, best = complete(restricted)
        fixed.add(restricted, strict, best, original)
    results = {f"radius{radius}": result for radius, result in scores.items()}
    results[f"radius1/{initial.bit_count()}-Masses"] = fixed
    return results, unseen


def evaluate(
    matrix: Projection, questions: list[Question], initial: int
) -> list[float]:
    """Report results for all questions in one pass."""
    scores, unseen = score(matrix, questions, initial)
    print(f"tokens={matrix.tokens} types={len(matrix.bits)} {unseen=}")
    print(HEADER)
    for name, result in scores.items():
        result.report(name)
    return scores["radius1"].credits


def run(directory: Path, split: str) -> None:
    """Add each training row once as the spacing decreases."""
    questions = list(starmap(question, cases(directory / f"{split}.tsv")))
    matrix = Projection(pair for origins, _ in questions for pair in origins)
    previous: list[float] = []
    prior_stride = initial = 0
    for stride in (1024, 256, 64, 16, 4, 1):
        with (directory / "train.txt").open(encoding="utf-8") as source:
            for i, line in enumerate(source):
                if i % stride == 0 and (not prior_stride or i % prior_stride):
                    matrix.observe(line.casefold().split())
        if not prior_stride:
            initial = (1 << len(matrix.bits)) - 1
        prior_stride = stride
        print(directory.name, split, f"1/{stride}")
        current = evaluate(matrix, questions, initial)
        if previous:
            growth(previous, current)
        previous = current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=("brown", "books", "wiki"), default="wiki")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    options = parser.parse_args()
    run(Path("tmp/symbols") / options.corpus, options.split)
