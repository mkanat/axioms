"""Independent checks of the determinant and broadcast arguments in §9."""

from __future__ import annotations

from itertools import product
from math import prod
from typing import TYPE_CHECKING

from .check import equal, require
from .walsh import determinant

if TYPE_CHECKING:
    from collections.abc import Callable

# All field operations below are modulo this prime.
_P = 11


def _cube(images: list[tuple[int, ...]]) -> int:
    """Directly evaluate the full table of multilinear indicators."""
    return (
        determinant(
            tuple(
                tuple(
                    prod(z if y >> i & 1 else 1 - z for i, z in enumerate(row)) % _P
                    for y in range(len(images))
                )
                for row in images
            )
        )
        % _P
    )


def _interpolate(values: list[int]) -> list[int]:
    """Newton interpolation at 0, 1, ... into ascending monomial order."""
    f = [0]
    basis = [1]
    for t, value in enumerate(values):
        scale = ((value - _evaluate(f, t)) * pow(_evaluate(basis, t), -1, _P)) % _P
        f = [(a + scale * b) % _P for a, b in zip(f, basis, strict=True)]
        basis = [
            (a - t * b) % _P for a, b in zip([0, *basis], [*basis, 0], strict=True)
        ]
        f.append(0)
    return f[:-1]


def _evaluate(f: list[int], t: int) -> int:
    return sum(c * pow(t, i, _P) for i, c in enumerate(f)) % _P


def _order(f: list[int], t: int) -> int:
    require(any(f))
    count = 0
    while not _evaluate(f, t):
        q = [0] * len(f)
        for i in range(len(f) - 1, 0, -1):
            q[i - 1] = (f[i] + t * q[i]) % _P
        equal(f[0], (-t * q[0]) % _P)
        f = q[:-1]
        count += 1
    return count


def _all_maps() -> int:
    """All two-input, two-output Boolean tables, including nonlinear ones."""
    max_degree = 2 * 4
    count = 0
    for target in product(range(4), repeat=4):
        samples = [
            [
                tuple(
                    ((1 - t) * (x >> i & 1) + t * (z >> i & 1)) % _P for i in range(2)
                )
                for x, z in enumerate(target)
            ]
            for t in range(_P)
        ]
        values = [_cube(table) for table in samples]
        equal(values[0], 1)
        f = _interpolate(values[: max_degree + 1])
        equal([_evaluate(f, t) for t in range(_P)], values)
        orders = [_order(f, t) for t in range(_P)]
        require(sum(orders) <= max_degree)
        for table, order in zip(samples, orders, strict=True):
            for mask in range(4):
                seen = {
                    tuple(z for i, z in enumerate(row) if mask >> i & 1)
                    for row in table
                }
                bits = (len(seen) - 1).bit_length()
                require(4 * (mask.bit_count() - bits) <= 2 * 2 * order)
        count += 1
    return count


def _nearest(x: int) -> int:
    """Correct the bit named by the XOR of the one-based positions."""
    syndrome = 0
    for i in range(x.bit_length()):
        if x >> i & 1:
            syndrome ^= i + 1
    return x ^ (1 << (syndrome - 1)) if syndrome else x


def _codes() -> list[tuple[int, int, int]]:
    stats = []
    for k in range(1, 5):
        n = (1 << k) - 1
        nearest = [_nearest(x) for x in range(1 << n)]
        centers = set(nearest)
        equal(len(centers), 1 << (n - k))
        for x, z in enumerate(nearest):
            equal(nearest[z], z)
            require((x ^ z).bit_count() <= 1)
        order = len(nearest) - len(centers)
        if n in {1, 3}:
            for t in range(_P):
                full = [
                    tuple(
                        ((1 - t) * (x >> i & 1) + t * (z >> i & 1)) % _P
                        for i in range(n)
                    )
                    for x, z in enumerate(nearest)
                ]
                equal(_cube(full), pow(1 - t, order, _P))
        stats.append((n, len(centers), order))
    return stats


def _scramble(x: int) -> int:
    """Toggle the third bit when both low bits are set."""
    low_bits = 0b11
    return x ^ (4 if x & low_bits == low_bits else 0)


def _sample(t: int, e: int, x: int, y: int) -> int:
    """Mix both sides in each of two affine replacements."""
    i, j = divmod(e, 3)
    a = (x >> i & 1) + t * ((x >> ((i + 1) % 3) & 1) + (y >> ((j + 2) % 3) & 1))
    b = (y >> j & 1) + t * ((x >> ((i + 2) % 3) & 1) - (y >> ((j + 1) % 3) & 1))
    return (a + b - a * b) % _P


def _polar(f: Callable[[int, int], int], x: int, y: int) -> int:
    return (f(x, 0) + f(0, y) - f(x, y) - f(0, 0)) % _P


def _report(t: int, e: int, rows: tuple[tuple[int, int], ...], *, left: bool) -> int:
    """Decode the sum without the Y assignments at a left site, or X at a right site."""
    total = 0
    for k, (p, q) in enumerate(rows):
        bit = 1 << k
        first = _scramble(p) ^ bit
        second = _scramble(q)
        if left:
            total += (
                _sample(t, e, bit, 0)
                + _sample(t, e, 0, second)
                - _sample(t, e, bit, first)
            )
        else:
            total += (
                _sample(t, e, second, 0)
                + _sample(t, e, 0, bit)
                - _sample(t, e, first, bit)
            )
        total -= _sample(t, e, 0, 0)
    return total % _P


def _rectangle() -> int:
    for t in range(_P):
        for e in range(9):

            def f(x: int, y: int, t: int = t, e: int = e) -> int:
                return _sample(t, e, x, y)

            entries = [_polar(f, 1 << (k // 3), 1 << (k % 3)) for k in range(9)]
            if t == 0:
                equal(entries, [int(k == e) for k in range(9)])
            for s in range(512):
                row = [(s >> (3 * i)) & 7 for i in range(3)]
                col = [
                    sum(((s >> (3 * i + j)) & 1) << i for i in range(3))
                    for j in range(3)
                ]
                wanted = sum(z for k, z in enumerate(entries) if s >> k & 1) % _P
                for left, neighbors in [(True, row), (False, col)]:
                    reports = tuple(
                        (_scramble((1 << k) ^ mask), _scramble(mask))
                        for k, mask in enumerate(neighbors)
                    )
                    equal(_report(t, e, reports, left=left), wanted)

    # At degree three the two ways of adding can differ.
    def cubic(x: int, y: int) -> int:
        return (x & 1) * (y & 1) * ((y >> 1) & 1)

    require(_polar(cubic, 1, 3) != (_polar(cubic, 1, 1) + _polar(cubic, 1, 2)) % _P)
    return 512 * 9 * 2 * _P


if __name__ == "__main__":
    print("Boolean maps", _all_maps())
    print("Length, centers, determinant order", _codes())
    print("Rectangle decodings", _rectangle())
