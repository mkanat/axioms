"""Use Triangle Inference on a three-Entity component of Hybrid Inference.

Line coordinates follow space-ai's space/inference/triangle.py. Here we retain
every allowed answer and also handle unbalanced premises. Assume consistency.
"""

# ruff: file-ignore[private-member-access]  # Reuse the exact baseline preparation.
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiment.
from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import cases, geometry
from ai.inference.experiments.algorithms.combinations.runner import run

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.combinations.runner import Suite

type Triple = tuple[int, int, int]
_AXES = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
_ALL = frozenset((-1, 0, 1))


def _negate(row: Triple) -> Triple:
    a, b, c = row
    return -a, -b, -c


def _dot(row: Triple, v: Triple) -> int:
    return row[0] * v[0] + row[1] * v[1] + row[2] * v[2]


def _slice(line: Triple, positive: set[Triple], zero: list[Triple]) -> int:
    """Return 0 for empty, 1 for boundary only, 2 for any noncollinear point."""
    a, b, c = line
    radius2 = -(a * b + b * c + c * a)
    if radius2 < 0:
        return 0
    # x = center + t*direction satisfies line.x=0, with fixed positive
    # sum(x)=3*norm-total². Heron's inequality simplifies to t² <= radius2.
    norm = _dot(line, line)
    total = a + b + c
    center = (norm - total * a, norm - total * b, norm - total * c)
    direction = (b - c, c - a, a - b)
    return _clip(center, direction, radius2, positive, zero)


def _clip(  # ruff: ignore[too-many-return-statements]  # Separate boundary cases.
    center: Triple,
    direction: Triple,
    radius2: int,
    positive: set[Triple],
    zero: list[Triple],
) -> int:
    bound = Fraction(radius2 + 1)
    low, high = -bound, bound
    for row in positive:
        value = _dot(center, row)
        slope = _dot(direction, row)
        if slope > 0:
            low = max(low, Fraction(-value, slope))
        elif slope < 0:
            high = min(high, Fraction(-value, slope))
        elif value <= 0:
            return 0
    if low >= high:
        return 0
    fixed: Fraction | None = None
    for row in zero:
        value = _dot(center, row)
        slope = _dot(direction, row)
        if not slope:
            if value:
                return 0
            continue
        point = Fraction(-value, slope)
        if not low < point < high or (fixed is not None and point != fixed):
            return 0
        fixed = point
    if fixed is not None:
        square = fixed * fixed
        return int(square <= radius2) + int(square < radius2)
    if radius2 == 0:
        return int(low < 0 < high)
    return (
        2
        if (low < 0 or low * low < radius2) and (high > 0 or high * high < radius2)
        else 0
    )


def _strict(positive: set[Triple]) -> bool:
    """Check a strict system on the triangle disk.

    When the center fails, head from a strict interior solution toward
    a generic point violating one condition arbitrarily near the center.
    The first boundary crossed belongs to a condition failing at the
    center. The other conditions are still strict. Conversely we can
    move such a boundary point slightly to the required side. Rows have
    already been reduced to primitive integers, dropping duplicates.
    """
    if any(a == b == c and a <= 0 for a, b, c in positive):
        return False
    if all(sum(row) > 0 for row in positive):
        return True
    return any(
        _slice(row, positive - {row}, []) == 2 for row in positive if sum(row) <= 0
    )


def _solve(target: Triple, positive: set[Triple], zero: list[Triple]) -> frozenset[int]:
    if not any(target):
        return frozenset({0})
    reverse = _negate(target)
    if zero:
        # Any prior equality leaves at most one free parameter.
        line, *rest = zero
        answers: set[int] = set()
        if _slice(line, positive, [*rest, target]):
            answers.add(0)
        if _slice(line, positive | {target}, rest):
            answers.add(1)
        if _slice(line, positive | {reverse}, rest):
            answers.add(-1)
        return frozenset(answers)
    tie = _slice(target, positive, [])
    if tie == 2:
        return _ALL
    if tie == 1 or (
        sum(target) and all(sum(row) == 0 for row in positive.difference(_AXES))
    ):
        sign = 1 if sum(target) > 0 else -1
        return frozenset({0, sign}) if tie else frozenset({sign})
    return frozenset({1 if _strict(positive | {target}) else -1})


class Triangle(geometry.Hybrid):
    """Replace Hybrid's solver only on components of exactly three Entities."""

    @staticmethod
    @override
    def _infer(
        target: geometry.Row, facts: list[geometry.Decision], deadline: float
    ) -> frozenset[int]:
        ids, kept = geometry._connected(target, facts)
        if len(ids) != 3:
            return geometry.Hybrid._infer(target, facts, deadline)
        ab, ac, bc = combinations(ids, 2)

        def triple(row: geometry.Row) -> Triple:
            return row.get(ab, 0), row.get(ac, 0), row.get(bc, 0)

        positive = set(_AXES)
        zero: list[Triple] = []
        for row, sign in kept:
            v = triple(row)
            if sign:
                positive.add(v if sign > 0 else _negate(v))
            elif row:
                zero.append(v)
        return _solve(triple(target), positive, zero)


def _balanced(seed: int) -> cases.Case:
    rng = Random(seed)
    a, b, c = rng.sample(range(3), 3)
    sign = rng.choice((-1, 0, 1))
    queries: list[cases.Query] = []
    expected: list[frozenset[int]] = []
    # Build an explicit drawing with A=0, C=4, B=1,2 or 3.
    coords = {a: 0, b: 2 + sign, c: 4}
    for _ in range(8):
        p, x, y = rng.sample(range(3), 3)
        depth = rng.randint(1, 4)

        def nest(n: int, anchor: int, level: int) -> cases.Point:
            return n if level == 0 else (anchor, nest(n, anchor, level - 1))

        queries.append((p, x, nest(y, p, depth)))
        delta = abs(coords[p] - coords[x]) * 2**depth - abs(coords[p] - coords[y])
        expected.append(frozenset({(delta > 0) - (delta < 0)}))
    return cases.Case([(b, a, c, sign)], queries, expected)


def _varied(seed: int) -> cases.Case:
    facts = cases._random_decisions(Random(seed), list(range(3)), 12)
    return cases.Case(
        facts[:4],
        [(p, x, y) for p, x, y, _ in facts[4:]],
        [frozenset({v}) for *_, v in facts[4:]],
    )


def suites() -> dict[str, Suite]:
    """Compare the triangle shortcut, including its preprocessing, with Hybrid."""
    return {
        "balanced": (
            _balanced,
            {
                "Hybrid": lambda c: geometry.Hybrid(c.facts),
                "Triangle": lambda c: Triangle(c.facts),
            },
        ),
        "partial": (
            lambda seed: cases.mixed(seed, partial=True),
            {
                "Hybrid": lambda c: geometry.Hybrid(c.facts),
                "Triangle": lambda c: Triangle(c.facts),
            },
        ),
        "varied": (
            _varied,
            {
                "Hybrid": lambda c: geometry.Hybrid(c.facts),
                "Triangle": lambda c: Triangle(c.facts),
            },
        ),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 27831)
