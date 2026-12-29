"""Check Coincident Marks before sending a question to Hybrid."""

# ruff: file-ignore[private-member-access]  # Reuse the existing Hybrid operations.
from __future__ import annotations

from math import gcd
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite
    from ai.inference.experiments.algorithms.geometry import Pair, Row


def _reduce(row: Row, basis: dict[Pair, Row]) -> Row:
    """Eliminate the first surviving coefficient using exact integer arithmetic."""
    while row:
        key = min(row)
        pivot = basis.get(key)
        if pivot is None:
            break
        a, b = row[key], pivot[key]
        row = {
            k: v
            for k in row.keys() | pivot.keys()
            if (v := b * row.get(k, 0) - a * pivot.get(k, 0))
        }
        divisor = gcd(*row.values())
        if divisor > 1:
            row = {k: v // divisor for k, v in row.items()}
    return row


class Cached(geometry.Hybrid):
    """Expand the given decisions once while retaining Hybrid's inference."""

    def __init__(self, facts: list[Decision]) -> None:
        """Prepare an immutable record for a batch."""
        super().__init__(facts)
        self.rows = [(geometry._row(p, x, y), sign) for p, x, y, sign in facts]

    @override
    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Apply the existing Hybrid solver to the cached rows."""
        deadline = perf_counter() + self.timeout_ms / 1000
        result = self._infer(geometry._row(subject, first, second), self.rows, deadline)
        geometry._remaining(deadline)
        return result


class Marks(Cached):
    """Test whether the known equalities make both alternatives coincide."""

    def __init__(self, facts: list[Decision]) -> None:
        """Build a sparse echelon basis for equality constraints."""
        super().__init__(facts)
        self.basis: dict[Pair, Row] = {}
        for row, sign in self.rows:
            if sign == 0 and (rest := _reduce(row, self.basis)):
                self.basis[min(rest)] = rest

    @override
    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Use the full solver whenever coincidence isn't established."""
        # This computes d(x,y)-d(x,x) internally. Never ask this as a question.
        if self.basis and not _reduce(geometry._row(first, second, first), self.basis):
            return frozenset({0})
        return super().answer(subject, first, second)


def _case(seed: int, hits: int) -> Case:
    """Use four independent groups, with two judges in each group.

    For each group set A=0, C=1, X=C/2^depth, M=X/2. The premises give
    AB=AM and DA=DC. On a hit also require BA=BX, placing B at M.
    On a miss require BA<BX. Choose B=(0,M) and D=(1/2,t) in the plane.
    For either D or (A,D), moving t over the reals gives all three answers.
    """
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    ids = rng.sample(range(16), 16)
    facts: list[Decision] = []
    tests: list[tuple[Query, frozenset[int]]] = []

    def halve(start: int, end: int, depth: int) -> Point:
        return (start, halve(start, end, depth - 1)) if depth else end

    for i in range(4):
        a, b, c, d = ids[4 * i : 4 * i + 4]
        x = halve(a, c, rng.randrange(4))
        m = (a, x)
        hit = i < hits
        facts.extend([(a, b, m, 0), (b, a, x, 0 if hit else -1), (d, a, c, 0)])
        expected = frozenset({0}) if hit else frozenset({-1, 0, 1})
        for judge in (d, (a, d)):
            q = (judge, b, m) if rng.randrange(2) else (judge, m, b)
            tests.append((q, expected))
    rng.shuffle(facts)
    rng.shuffle(tests)
    return Case(facts, [q for q, _ in tests], [s for _, s in tests], complete=True)


def suites() -> dict[str, Suite]:
    """Compare with both ordinary Hybrid and a cache-only control."""

    def suite(hits: int) -> Suite:
        return (
            lambda seed: _case(seed, hits),
            {
                "Hybrid": lambda c: geometry.Hybrid(c.facts),
                "Cached": lambda c: Cached(c.facts),
                "Marks": lambda c: Marks(c.facts),
            },
        )

    return {"none": suite(0), "quarter": suite(1), "all": suite(4)}


if __name__ == "__main__":
    from ai.inference.experiments.algorithms.combinations.runner import run

    run(suites(), Path(__file__).with_suffix(".csv"), 27835)
