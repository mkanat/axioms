"""Project positive squared-distance constraints onto the proposed comparison.

A one-dimensional linear projection can settle a forced answer. For a
non-singleton result, or excessive growth, defer to exact Hybrid geometry.
"""

from __future__ import annotations

import itertools
from math import gcd
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms.cases import Case, mixed
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.geometry import Hybrid, _connected, _remaining  # ruff: ignore[import-private-name]  # Share Hybrid preprocessing without charging twice.

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.combinations.runner import Suite
    from ai.inference.experiments.algorithms.geometry import Decision, Fact, Row

type Vector = tuple[int, ...]

# Bound speculative Fourier-Motzkin work before reverting to Hybrid.
_MAX_ROWS = 64
_MAX_PAIRS = 24


def _combine(a: Vector, b: Vector) -> Vector:
    """Eliminate the first variable from a, given a positive pivot in b."""
    row = tuple(b[0] * x - a[0] * y for x, y in zip(a[1:], b[1:], strict=True))
    divisor = gcd(*row)
    return row if divisor <= 1 else tuple(x // divisor for x in row)


def project(
    target: Row, facts: list[Decision], deadline: float
) -> frozenset[int] | None:
    """Return a forced sign or None if this relaxation was inconclusive."""
    if not target:
        return frozenset({0})
    pairs = sorted(set(target).union(*(row.keys() for row, _ in facts)))
    n = len(pairs)
    if n > _MAX_PAIRS or n + len(facts) > _MAX_ROWS:
        return None
    # z is the last column. Preserve the equation target - z = 0.
    equalities: list[Vector] = [(*(target.get(p, 0) for p in pairs), -1)]
    strict = {tuple(int(i == j) for j in range(n + 1)) for i in range(n)}
    for row, sign in facts:
        coefficients = (*(row.get(p, 0) for p in pairs), 0)
        if sign:
            strict.add(tuple(sign * x for x in coefficients))
        else:
            equalities.append(coefficients)
    for _ in pairs:
        _remaining(deadline)
        pivot = next((v for v in equalities if v[0]), None)
        if pivot is not None:
            if pivot[0] < 0:
                pivot = tuple(-x for x in pivot)
            equalities = [_combine(v, pivot) if v[0] else v[1:] for v in equalities]
            strict = {_combine(v, pivot) if v[0] else v[1:] for v in strict}
        else:
            equalities = [v[1:] for v in equalities]
            low = [v for v in strict if v[0] > 0]
            high = [v for v in strict if v[0] < 0]
            if len(low) * len(high) > _MAX_ROWS:
                return None
            strict = {v[1:] for v in strict if not v[0]}
            strict.update(_combine(a, b) for a in high for b in low)
            if len(strict) > _MAX_ROWS:
                return None
    return _read_projection(equalities, strict)


def _read_projection(
    equalities: list[Vector], strict: set[Vector]
) -> frozenset[int] | None:
    # Consistency ensures all remaining inequalities require the same sign.
    if any(v[0] for v in equalities):
        return frozenset({0})
    if strict:
        return frozenset({1 if next(iter(strict))[0] > 0 else -1})
    return None


class Elimination(Hybrid):
    """Run the linear test and exact fallback on the same wall-clock budget."""

    @staticmethod
    @override
    def _infer(target: Row, facts: list[Decision], deadline: float) -> frozenset[int]:
        _, kept = _connected(target, facts)
        answer = project(target, kept, deadline)
        if answer is not None:
            return answer
        return Hybrid._infer(target, facts, deadline)  # ruff: ignore[private-member-access]  # Reuse Hybrid without a fresh budget.


def chain(seed: int, size: int) -> Case:
    """Require successive distances to at least double from one subject."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    a, *neighbors = rng.sample(range(size), size)
    facts: list[Fact] = []
    for left, right in itertools.pairwise(neighbors):
        v = rng.choice((-1, 0))
        facts.append((a, left, (a, right), v))
    rng.shuffle(facts)
    target = (a, (a, neighbors[-1]))
    tie = size == 4 and all(v == 0 for *_, v in facts)
    if rng.randrange(2):
        return Case(
            facts,
            [(a, neighbors[0], target)],
            [frozenset({0 if tie else -1})],
            complete=True,
        )
    return Case(
        facts,
        [(a, target, neighbors[0])],
        [frozenset({0 if tie else 1})],
        complete=True,
    )


def suites() -> dict[str, Suite]:
    """Compare a linearly forced chain, geometric boundary cases and mixed data."""
    methods: dict[str, Setup] = {
        "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
        "Elimination": lambda c: Elimination(c.facts, timeout_ms=BUDGET_MS),
    }
    return {
        "chain4": (lambda seed: chain(seed, 4), methods),
        "chain7": (lambda seed: chain(seed, 7), methods),
        "partial": (lambda seed: mixed(seed, partial=True), methods),
        "mixed": (lambda seed: mixed(seed, partial=False), methods),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 27834)
