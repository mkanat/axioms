"""Remove columns of a trained token table using only forced judgments."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.compression.tokens.basis import (
    incident,
    neighbors,
    reduce_facts,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.inference.experiments.compression.tokens.basis import Basis

type Rows = Sequence[Sequence[float]]
type Gaps = tuple[int, ...]


def integer_rows(rows: Rows) -> list[list[int]]:
    """Give every binary weight the same positive scale, preserving exact ratios."""
    if len(rows) < 3 or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError("Expected three or more rows of equal, positive width")
    # Floating-point weights are dyadic, so the largest denominator is a
    # common multiple. No conversion to lower precision and no square roots.
    parts = [[v.as_integer_ratio() for v in row] for row in rows]
    unit = max(d for row in parts for _, d in row)
    return [[v * (unit // d) for v, d in row] for row in parts]


def contributions(rows: Rows) -> list[list[int]]:
    """Compute each column's contribution to every squared distance, exactly."""
    integers = integer_rows(rows)
    return [
        [(u - v) ** 2 for u, v in zip(a, b, strict=True)]
        for a, b in combinations(integers, 2)
    ]


def distances(rows: Rows) -> list[int]:
    """Return squared distances in a common unit specific to this table."""
    return [sum(row) for row in contributions(rows)]


def satisfies(basis: Basis, values: Sequence[int]) -> bool:
    """Check the necessary and sufficient premises on a proposed replacement."""
    if len(values) != basis.n * (basis.n - 1) // 2:
        raise ValueError("Wrong number of differences")
    for f in basis.facts:
        gap = values[f.second] - values[f.first]
        if (f.equal and gap != 0) or (not f.equal and gap <= 0):
            return False
    return True


def mismatches(n: int, before: Sequence[int], after: Sequence[int]) -> int:
    """Count changed answers by direct comparisons, independent of the proof."""
    return sum(
        ((before[i] < before[j]) != (after[i] < after[j]))
        or ((before[i] > before[j]) != (after[i] > after[j]))
        for edges in incident(n)
        for i, j in combinations(edges, 2)
    )


@dataclass(frozen=True)
class Reduction:
    """Report the premise set, single deletions and one jointly valid subset."""

    basis: Basis
    single: tuple[int, ...]
    kept: tuple[int, ...]


def _removable(current: Gaps, column: Gaps, ties: int) -> bool:
    # All equalities precede strict comparisons. A single deletion must
    # contribute zero to each tie and leave every strict gap positive.
    if ties and any(column[:ties]):
        return False
    return all(current[i] > column[i] for i in range(ties, len(current)))


def _shrink(
    left: list[int], current: Gaps, columns: list[Gaps], ties: int
) -> list[int]:
    while len(left) > 1:
        size = len(left)
        kept: list[int] = []
        for k in left:
            if (not kept and k == left[-1]) or not _removable(
                current, columns[k], ties
            ):
                kept.append(k)
            else:
                current = tuple(a - b for a, b in zip(current, columns[k], strict=True))
        left = kept
        if len(left) == size:
            break
    return left


def remove_columns(rows: Rows, *, trials: int = 16) -> Reduction:
    """Search for a small subset. Only the premise check certifies a deletion."""
    if trials < 1:
        raise ValueError("At least one deletion order is required")
    n = len(rows)
    terms = contributions(rows)
    before = [sum(row) for row in terms]
    small = reduce_facts(n, neighbors(n, before))
    # Use the retained premises alone. Order the tightest checks first.
    basis = reduce_facts(n, small.facts)
    facts = sorted(basis.facts, key=lambda f: before[f.second] - before[f.first])
    ties = sum(f.equal for f in facts)
    initial = tuple(before[f.second] - before[f.first] for f in facts)
    columns = [
        tuple(terms[f.second][k] - terms[f.first][k] for f in facts)
        for k in range(len(rows[0]))
    ]
    best = tuple(range(len(columns)))
    single = tuple(k for k in best if _removable(initial, columns[k], ties))
    if single:
        rng = Random(0)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible deletion orders
        for _ in range(trials):
            left = list(range(len(columns)))
            rng.shuffle(left)
            left = _shrink(left, initial, columns, ties)
            if len(left) < len(best):
                best = tuple(sorted(left))
    after = distances([[row[k] for k in best] for row in rows])
    if not satisfies(basis, after) or mismatches(n, before, after):
        raise AssertionError("A nonpremise changed despite a valid certificate")
    return Reduction(basis, single, best)
