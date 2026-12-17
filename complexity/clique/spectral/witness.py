"""Exact spectral tests and a short list of integer directions."""

from __future__ import annotations

from itertools import combinations
from math import isqrt
from typing import TYPE_CHECKING

from complexity.clique.codec.digits import require

if TYPE_CHECKING:
    from complexity.clique.codec.palette import Graph

type Vector = tuple[int, ...]

GRID = 16


def _backsolve(rows: list[list[int]], size: int, det: int) -> Vector:
    """Make the last Schur complement explicit, scaled by the leading minor."""
    out = [0] * len(rows)
    out[size] = det
    for i in reversed(range(size)):
        rhs = -sum(rows[i][j] * out[j] for j in range(i + 1, size + 1))
        out[i], residual = divmod(rhs, rows[i][i])
        require(residual == 0, "Cramer denominator did not clear")
    return tuple(out)


def direction(graph: Graph, sign: int, threshold: int) -> Vector | None:
    """Return an integer vector of Rayleigh quotient at least threshold, if one exists."""
    n = len(graph)
    rows = [
        [threshold if i == j else sign * (1 - 2 * (row >> j & 1)) for j in range(n)]
        for i, row in enumerate(graph)
    ]
    previous = 1
    for k, upper in enumerate(rows):
        pivot = upper[k]
        if pivot <= 0:
            return _backsolve(rows, k, previous)
        for i in range(k + 1, n):
            row = rows[i]
            cross = upper[i]
            for j in range(i, n):
                row[j] = (pivot * row[j] - cross * upper[j]) // previous
        previous = pivot
    return None


def maximum(graph: Graph, threshold: int) -> tuple[int, int, Vector] | None:
    """Find the integer part of the absolute norm when it meets the threshold."""
    best = None
    lo = threshold
    for sign in (1, -1):
        vec = direction(graph, sign, lo)
        if vec is None:
            continue
        hi = len(graph)
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            other = direction(graph, sign, mid)
            if other is None:
                hi = mid
            else:
                vec = other
                lo = mid
        best = sign, lo, vec
        lo += 1
    return best


def norm2(vec: Vector) -> int:
    """Compute squared length."""
    return sum(x * x for x in vec)


def energy(graph: Graph, sign: int, vec: Vector) -> int:
    """Evaluate the signed quadratic form on a vector."""
    return (
        2
        * sign
        * sum(
            vec[i] * vec[j] * (2 * (graph[i] >> j & 1) - 1)
            for i, j in combinations(range(len(vec)), 2)
        )
    )


def _floor(x: int, n: int, length: int) -> int:
    """Take floor of the scaled component by squaring, including negative inputs."""
    square = 3 * n * (GRID * x) ** 2
    divisor = 2 * length
    value = isqrt(square // divisor)
    return value if x >= 0 else -value - int(value**2 * divisor < square)


def shifted(vec: Vector) -> tuple[Vector, ...]:
    """Normalize to squared length 3n/2 and round to sixteen shifted integer lattices.

    Each output is multiplied by 16. Ties go toward positive infinity.
    """
    length = norm2(vec)
    floors = [_floor(x, len(vec), length) for x in vec]
    return tuple(
        tuple(((f - s + GRID // 2) // GRID) * GRID + s for f in floors)
        for s in range(GRID)
    )
