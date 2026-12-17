"""A reversible unbounded integer code with rounded-up rational weights."""

from __future__ import annotations

from bisect import bisect_right
from itertools import accumulate, combinations
from math import isqrt
from typing import TYPE_CHECKING

from complexity.clique.codec.digits import require
from complexity.clique.codec.matrix import mirror

from .witness import GRID, energy, norm2

if TYPE_CHECKING:
    from complexity.clique.codec.palette import Graph

    from .witness import Vector


def _ceil(a: int, b: int) -> int:
    return -(-a // b)


def scale(n: int) -> int:
    """Keep denominators polynomial even for very rare symbols."""
    return 1024 * n**3


def mass(y: int, unit: int) -> int:
    """Interpolate powers of two at successive integer energies and round up."""
    h, r = divmod(y * y, 2 * GRID**2)
    return _ceil((4 * GRID**2 - r) * unit, 4 * GRID**2 << h)


def _alphabet(n: int, shift: int) -> tuple[int, tuple[int, ...]]:
    limit = isqrt(3 * n // 2) + 2
    first = shift - limit * GRID
    weights = (mass(first + GRID * i, scale(n)) for i in range(2 * limit + 1))
    return first, tuple(accumulate(weights, initial=0))


def _edge(q2: int, prod: int, unit: int) -> tuple[int, int]:
    """Give the mass of minus one and the total for a single signed pair."""
    d = 3 * q2**2 + prod**2
    e = 3 * prod * q2
    minus = _ceil(unit * (d - e), 2 * d)
    return minus, minus + _ceil(unit * (d + e), 2 * d)


def push(x: int, start: int, size: int, total: int) -> int:
    """Push a symbol with its interval in a partition of the remainders."""
    high, low = divmod(x, size)
    return high * total + start + low


def encode(graph: Graph, sign: int, vec: Vector) -> tuple[int, int]:
    """Send edges, then the direction needed to read those edges."""
    n = len(vec)
    unit = scale(n)
    b = energy(graph, sign, vec)
    q2 = norm2(vec) ** 2
    x = 0
    for i, j in combinations(reversed(range(n)), 2):
        minus, total = _edge(q2, b * vec[i] * vec[j], unit)
        if sign * (2 * (graph[i] >> j & 1) - 1) == 1:
            x = push(x, minus, total - minus, total)
        else:
            x = push(x, 0, minus, total)
    first, bounds = _alphabet(n, vec[0] % GRID)
    for y in reversed(vec):
        i = (y - first) // GRID
        x = push(x, bounds[i], bounds[i + 1] - bounds[i], bounds[-1])
    return b, x


def decode(n: int, sign: int, shift: int, b: int, x: int) -> Graph:
    """Read the vector before reconstructing any signed pairs."""
    first, bounds = _alphabet(n, shift)
    out = []
    for _ in range(n):
        high, r = divmod(x, bounds[-1])
        i = bisect_right(bounds, r) - 1
        out.append(first + i * GRID)
        x = high * (bounds[i + 1] - bounds[i]) + (r - bounds[i])
    vec = tuple(out)
    unit = scale(n)
    q2 = norm2(vec) ** 2
    require(q2 > 0, "Missing direction")
    half = [0] * n
    for i in range(1, n):
        for j in range(i):
            minus, total = _edge(q2, b * vec[i] * vec[j], unit)
            high, r = divmod(x, total)
            sigma = 1 if r >= minus else -1
            x = high * (total - minus) + (r - minus) if sigma == 1 else high * minus + r
            if sigma == sign:
                half[i] |= 1 << j
    graph = tuple(mirror(half))
    require(x == 0 and energy(graph, sign, vec) == b, "Inconsistent integer code")
    return graph
