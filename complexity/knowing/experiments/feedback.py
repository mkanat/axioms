"""Read and exclude binary recurrence patterns, one position at a time.

The checking procedure takes a proposed reply sheet as an integer, with
position zero in its low bit. The search has no access to parity scores.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence


def width(positions: int, terms: int) -> int:
    """Bound the register length using only the two size parameters."""
    if positions < 0 or terms < 0:
        raise ValueError("Negative size")
    return 1 + ((terms + 1) ** 2 * positions).bit_length()


def _apply(rows: Sequence[int], vector: int) -> int:
    """Left multiplication of the matrix by a row vector in the binary field."""
    total = 0
    while vector:
        i = vector.bit_length() - 1
        total ^= rows[i]
        vector ^= 1 << i
    return total


def row(k: int, p: int, position: int) -> int:
    """Compute e0 times a power of the companion matrix by binary powering."""
    if k <= 0 or not 0 <= p < 1 << k or position < 0:
        raise ValueError("Invalid feedback width, coefficient or position")
    square = (*[1 << (i + 1) for i in range(k - 1)], p)
    result = 1
    while position:
        if position & 1:
            result = _apply(square, result)
        square = tuple(_apply(square, a) for a in square)
        position >>= 1
    return result


def bit(k: int, label: int, position: int) -> int:
    """Read the addressed bit without enumerating its predecessors."""
    if not 0 <= label < 1 << (2 * k):
        raise ValueError("Label out of range")
    p = label & ((1 << k) - 1)
    seed = label >> k
    return (row(k, p, position) & seed).bit_count() & 1


def sheet(m: int, k: int, label: int) -> int:
    """Assemble just the prefix used by the test."""
    if m < 0:
        raise ValueError("Negative length")
    return sum(bit(k, label, j) << j for j in range(m))


def choose(m: int, b: int, accepts: Callable[[int], bool]) -> int:
    """Find a rejected label, with zero as fallback on an unpromised input."""
    k = width(m, b)
    for p in range(1 << k):
        rows = tuple(row(k, p, i) for i in range(m))
        for seed in range(1 << k):
            candidate = sum(
                ((a & seed).bit_count() & 1) << i for i, a in enumerate(rows)
            )
            if not accepts(candidate):
                return p | (seed << k)
    return 0


def dependence(rows: Sequence[int], d: int) -> int:
    """Find a nonempty subset of d+1 rows of width d whose XOR is zero."""
    if d < 0 or len(rows) != d + 1 or any(not 0 <= a < 1 << d for a in rows):
        raise ValueError("Expected d+1 rows of d bits")
    live = {i: (a, 1 << i) for i, a in enumerate(rows)}
    for j in range(d):
        pivot = next((i for i, (a, _) in live.items() if (a >> j) & 1), None)
        if pivot is None:
            continue
        base, original = live.pop(pivot)
        for i, (a, indices) in live.items():
            if (a >> j) & 1:
                live[i] = a ^ base, indices ^ original
    return next(iter(live.values()))[1]


def full_cycle(k: int) -> int:
    """Take the first word giving a full cycle through the nonzero rows."""
    if k <= 0:
        raise ValueError("Empty register")
    size = 1 << k
    for p in range(size):
        if row(k, p, size - 1) == 1 and {row(k, p, j) for j in range(size - 1)} == set(
            range(1, size)
        ):
            return p
    raise ArithmeticError("No full cycle")


def coefficients(k: int, base: int, d: int) -> int:
    """Represent the kth power as a combination of earlier powers."""
    if k <= 0 or not 0 <= d < 1 << k or not 0 <= base < 1 << k:
        raise ValueError("Invalid register data")
    powers = [1, *[row(k, base, (d - 1) * j) if d else 0 for j in range(1, k + 1)]]
    return next(p for p in range(1 << k) if _apply(powers, p) == powers[k])


def samples(m: int, k: int) -> list[int]:
    """Print all sheets, with multiplicity, without any supplied field."""
    if m < 0:
        raise ValueError("Negative length")
    p = full_cycle(k)
    result = []
    for d in range(1 << k):
        f = coefficients(k, p, d)
        rows = [row(k, f, i) for i in range(m)]
        result.extend(
            sum(((a & y).bit_count() & 1) << i for i, a in enumerate(rows))
            for y in range(1 << k)
        )
    return result


def balanced(m: int, b: int) -> list[int]:
    """Give a multiset with bias at most 1/b on every nonempty parity."""
    if m < 0 or b < 1:
        raise ValueError("Invalid size or reciprocal bias")
    return samples(m, ((b + 1) * m + 1).bit_length())
