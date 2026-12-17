"""Rank histories of restricted probe columns with no padded coefficients."""

from __future__ import annotations

from functools import lru_cache
from math import comb, factorial
from typing import TYPE_CHECKING

from .digits import bitset, ones, require
from .distinct import Schedule
from .matrix import Basis
from .palette import full

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .distinct import Labels


@lru_cache(maxsize=32)
def _row(k: int) -> tuple[int, ...]:
    # Fill each row from its predecessor. A bounded cache of individual
    # recursive entries can lose needed terms as the probe length increases.
    row = [1]
    for j in range(1, k + 1):
        row.append(0)
        for i in range(j, 0, -1):
            row[i] = row[i - 1] + (row[i] << i)
        row[0] = 0
    return tuple(row)


def headers(k: int, r: int) -> int:
    """Count masks with final rank r, using the current rank at each step."""
    return _row(k)[r] if 0 <= r <= k else 0


def _ranges(z: int, k: int) -> Iterator[tuple[int, int]]:
    for r in range(min(z, k), 0, -1):
        yield r, headers(k, r) * full(z, r)


@lru_cache(maxsize=1200)
def limit(z: int, k: int) -> int:
    """Bound the singleton range by the cheaper of subset and history ranks."""
    raw = comb(1 << k, z)
    if z == 0 or raw == 0:
        return raw
    return min(raw, sum(v for _, v in _ranges(z, k)) // factorial(z))


def encode(single: Labels, k: int, inputs: Labels) -> int:
    """Identify the first integer for this history of independent probes."""
    z = len(single)
    basis = Basis()
    basis.insert((1 << z) - 1)
    index = 0
    for j in range(1, k):
        candidate = bitset(v for v, row in enumerate(inputs) if row >> j & 1)
        if basis.insert(candidate):
            continue
        answer = bitset(v for v, c in enumerate(single) if c >> (j - 1) & 1)
        rank = len(basis.pivots)
        index = headers(j, rank - 1) + (index << rank) + basis.solve(answer)
    r = len(basis.pivots)
    offset = sum(size for p, size in _ranges(z, k) if p > r)
    return offset + index * full(z, r)


def _dependent(k: int, r: int, index: int) -> dict[int, int]:
    parts: dict[int, int] = {}
    for j in range(k - 1, 0, -1):
        first = headers(j, r - 1)
        if index < first:
            r -= 1
        else:
            index, parts[j] = divmod(index - first, 1 << r)
    require(index == 0 and r == 1, "Invalid mask")
    order = [0]
    dep: dict[int, int] = {}
    for j in range(1, k):
        if j in parts:
            dep[j] = bitset(order[i] for i in ones(parts[j]))
        else:
            order.append(j)
    return dep


def decode(z: int, k: int, point: int) -> Schedule:
    """Find the coefficient schedule containing a given labeled position."""
    base = 0
    for r, amount in _ranges(z, k):
        if point < base + amount:
            scale = full(z, r)
            index = (point - base) // scale
            return Schedule(_dependent(k, r, index), base + index * scale, scale)
        base += amount
    raise ValueError("Unknown mask")
