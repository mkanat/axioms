"""Verify five-word examples, including Euclidean drawings of the observed answers."""

from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from ai.inference.experiments.behavior.failed.sequences.forcing import comparison
from ai.inference.experiments.behavior.failed.sequences.texts import FOX
from ai.inference.experiments.behavior.failed.sequences.trial import (
    exact,
    interaction,
    sign,
)

# Each consecutive pair favors the first, then the last of the fixed alternatives.
SAMPLES = {
    "smol": (
        "advises",
        "jumped",
        "helped",
        "made",
        "continues",
        "continued",
        "squirrel",
        "obscured",
    ),
    "pythia": ("lady", "gentleman"),
}

# Each bit denotes a position in "the quick brown fox W".
WORDS = tuple(1 << i for i in range(5))
PAIRS = tuple(a | b for a, b in combinations(WORDS, 2))
ADJACENT = tuple(3 << i for i in range(4))
TARGET = (6, 1, 8)


def questions(pairs: tuple[int, ...]) -> tuple[tuple[int, int, int], ...]:
    """Allow one word or one pair per participant, with equal-sized alternatives."""
    parts = WORDS + pairs
    return tuple(
        (x, y, z)
        for x in parts
        for y, z in combinations(parts, 2)
        if not (x & y or y & z or x & z) and y.bit_count() == z.bit_count()
    )


def members(m: int) -> tuple[int, ...]:
    """Recover word positions for a Collection."""
    return tuple(i for i, bit in enumerate(WORDS) if bit & m)


SINGLES = questions(())
LOCAL = questions(ADJACENT)
ALL = questions(PAIRS)


class Sheet(NamedTuple):
    """Separate the order of individual differences from actual phrase choices."""

    order: tuple[int, ...]
    answers: dict[tuple[int, int, int], int]

    def changed(
        self, other: Sheet, *, adjacent: bool = True
    ) -> set[tuple[int, int, int]]:
        """Compare just the two observed sets of answers."""
        return {
            q
            for q in (LOCAL if adjacent else ALL)
            if self.answers[q] != other.answers[q]
        }


def observe(scores: dict[int, int]) -> Sheet:
    """Read individual and grouped interactions from complete deletion scores."""
    individual = [interaction(scores, i, j) for i, j in combinations(WORDS, 2)]
    order = tuple(sign(a - b) for a, b in combinations(individual, 2))
    answers = {
        (x, y, z): sign(interaction(scores, x, y) - interaction(scores, x, z))
        for x, y, z in ALL
    }
    return Sheet(order, answers)


def verify_geometry(model: str, left: Sheet, right: Sheet) -> None:
    """Verify both signs and a tie while moving only one squared distance."""
    if model == "smol":
        base = [108, 102, 110, 116, 100, 106, 121, 104, 114, 112]
        queries = LOCAL
    elif model == "pythia":
        base = [210, 208, 212, 214, 200, 202, 204, 216, 226, 234]
        queries = ALL
    else:
        raise ValueError("Unknown drawing")
    if left.order != right.order or left.changed(right, adjacent=model == "smol") != {
        TARGET
    }:
        raise AssertionError("Other judgments changed")
    for answer, reference in ((1, left), (0, left), (-1, right)):
        distances = base.copy()
        distances[0] -= answer
        if min(distances) <= 4 * (max(distances) - min(distances)):
            raise AssertionError("The Euclidean bound failed")
        order = tuple(sign(b - a) for a, b in combinations(distances, 2))
        if order != reference.order:
            raise AssertionError("The order differs from the measurement")
        for q in queries:
            expected = 0 if answer == 0 and q == TARGET else reference.answers[q]
            form = comparison(5, *(members(x) for x in q))
            if sign(form.value(distances)) != expected:
                raise AssertionError(f"Wrong drawing for {q}")


def verify(model: str, rows: dict[str, dict[str, float]]) -> dict[str, Sheet]:
    """Check the examples selected during the vocabulary search."""
    cases = {w: observe(exact(rows[FOX + " " + w])) for w in SAMPLES[model]}
    if model == "smol":
        a, b = cases["jumped"], cases["advises"]
        if a.order == b.order or any(a.answers[q] != b.answers[q] for q in SINGLES):
            raise AssertionError(
                "Expected the same individual answers and a different order"
            )
        a, b = cases["helped"], cases["made"]
        if a.order != b.order or any(a.answers[(x, 1, 8)] != 1 for x in (2, 4)):
            raise AssertionError("Expected both words to favor the")
        a, b = cases["continues"], cases["continued"]
        if a.order != b.order or a.changed(b) != {TARGET}:
            raise AssertionError("Expected just one change")
        if any(a.answers[(x, 1, 4)] != v for x, v in [(8, 1), (16, 1), (24, -1)]):
            raise AssertionError("Expected an Agreement violation elsewhere")
    words = SAMPLES[model]
    for i, w in enumerate(words):
        expected = 1 if i % 2 == 0 else -1
        if cases[w].answers[TARGET] != expected:
            raise AssertionError(f"Unexpected target for {w}")
    verify_geometry(model, cases[words[-2]], cases[words[-1]])
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    for name in SAMPLES:
        data = json.loads(
            (args.directory / (name + "-fox.json")).read_text(encoding="utf-8")
        )
        sheets = verify(name, data)
        for word in sheets:
            row = data[FOX + " " + word]
            unit = max(v.as_integer_ratio()[1] for v in row.values())
            scores = exact(row)
            print(
                name,
                word,
                *(
                    round(
                        (interaction(scores, x, 1) - interaction(scores, x, 8)) / unit,
                        6,
                    )
                    for x in (2, 4, 6)
                ),
            )
        print(
            "Verified both drawings and the tie for",
            len(LOCAL if name == "smol" else ALL),
            "questions",
        )
