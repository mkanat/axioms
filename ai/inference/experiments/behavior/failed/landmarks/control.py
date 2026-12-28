"""Reproduce a sense switch in a transparent table with no transformer."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product, starmap
from math import isqrt
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.landmarks.projection import (
    Observer,
    locate,
    squared,
)

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.landmarks.projection import Interval

type Row = tuple[Fraction, ...]
type Table = tuple[Row, ...]
type Direction = tuple[int, int, int, int]

# Columns of a drawing are unlabelled. Names only identify the five rows.
NAMES = ("bank", "lender", "shore", "money", "water")
DIRECTIONS: tuple[Direction, ...] = (
    (49, 5, 5, 7),
    (7, 7, 1, 1),
    (4, 4, 4, 1),
    (1, 1, 1, 1),
)


def points(bank: Fraction = Fraction(8)) -> Table:
    """Return a constructed five-token drawing in four dimensions."""
    return (
        (bank, Fraction(0), Fraction(0), Fraction(0)),
        tuple(map(Fraction, (22, 0, 0, 4))),
        tuple(map(Fraction, (-10, 0, 0, 4))),
        tuple(map(Fraction, (5, 4, 0, -2))),
        tuple(map(Fraction, (-8, 4, 6, -3))),
    )


def turn(data: Table, direction: Direction) -> Table:
    """Give the first axis the specified direction by an exact orthogonal map."""
    a, b, c, d = direction
    length = isqrt(sum(x * x for x in direction))
    matrix = (
        (a, -b, -c, -d),
        (b, a, -d, c),
        (c, d, a, -b),
        (d, -c, b, a),
    )
    if not length or length**2 != sum(x * x for x in direction):
        raise ValueError("Expected a positive integral norm")
    return tuple(
        tuple(
            sum((p * q for p, q in zip(x, row, strict=True)), Fraction(0)) / length
            for row in matrix
        )
        for x in data
    )


def _answers(data: Table) -> tuple[int, ...]:
    answers = []
    for i, x in enumerate(data):
        for j, k in combinations((t for t in range(len(data)) if t != i), 2):
            gap = squared(x, data[j]) - squared(x, data[k])
            answers.append((gap > 0) - (gap < 0))
    return tuple(answers)


def contextual(data: Table) -> tuple[int, ...]:
    """Ask each of the three questions in each context."""
    bank, lender, shore, money, water = data
    choices = []
    for cue in (money, water):
        mark = tuple((p + q) / 2 for p, q in zip(bank, cue, strict=True))
        choices.extend(_answers((mark, lender, shore)))
    return tuple(choices)


def mask_counts(data: Table) -> tuple[int, ...]:
    """Count all bank masks preserving the 30 individual and 6 contextual answers."""
    initial = _answers(data) + contextual(data)
    counts = [0] * 5
    for mask in product((0, 1), repeat=4):
        row = tuple(u * v for u, v in zip(data[0], mask, strict=True))
        edited = (row, *data[1:])
        if _answers(edited) + contextual(edited) == initial:
            counts[sum(mask)] += 1
    return tuple(counts)


def profile(data: Table) -> tuple[Interval, ...]:
    """Infer the two contextual choices from separate comparisons of bank and its cues."""
    bank, lender, shore, money, water = data
    values = []
    for x in (bank, money, water):
        observer = Observer(x, shore, lender)
        result = locate(observer.ask)
        if result.low != result.high or result.low != observer.exact():
            raise AssertionError("Expected a dyadic position for these examples")
        values.append(result)
    # The observer never received a Collection containing bank and its cue.
    predictions = [values[0].join(t).choice() for t in values[1:]]
    # The contextual questions put lender first, so reverse the sign.
    if predictions != [-x for x in contextual(data)[::3]]:
        raise AssertionError("Incorrect contextual prediction")
    return tuple(values)


def lengths(data: Table) -> tuple[Fraction, ...]:
    """Measure every squared distance in the drawing."""
    return tuple(starmap(squared, combinations(data, 2)))


def ordering(data: Table) -> list[int]:
    """Return a strict total order, including comparisons of disjoint pairs."""
    distances = lengths(data)
    if len(set(distances)) < len(distances):
        raise ValueError("Expected a strict order")
    return sorted(range(len(distances)), key=distances.__getitem__)


def main() -> None:
    """Check both invariance and a difference that individual judgments cannot reveal."""
    base = points()
    for direction in DIRECTIONS:
        result = turn(base, direction)
        if lengths(result) != lengths(base) or contextual(result) != contextual(base):
            raise AssertionError("The drawing changed")
        print(
            direction,
            "counts by retained width",
            mask_counts(result),
            "positions",
            [str(t.low) for t in profile(result)],
        )
    for bank in (Fraction(27, 4), Fraction(7), Fraction(8)):
        data = points(bank)
        if ordering(data) != ordering(base):
            raise AssertionError("The individual Ordering changed")
        b, m, w = profile(data)
        print(
            "bank",
            bank,
            "contextual positions",
            b.join(m).low,
            b.join(w).low,
            "answers",
            contextual(data),
        )


if __name__ == "__main__":
    main()
