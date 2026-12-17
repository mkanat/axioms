"""Enumerate public affine filters and all adaptive choices after the draw."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product

from .check import equal, require


@cache
def filters(width: int, bits: int) -> Counter[int]:
    """Count seeds by the exact subset of words sent to zero."""
    m = 1 << width
    full = (1 << m) - 1
    rows = [
        sum(1 << x for x in range(m) if (x & a).bit_count() % 2 == b)
        for a, b in product(range(m), range(2))
    ]
    ways = Counter({full: 1})
    for _ in range(bits):
        nxt: Counter[int] = Counter()
        for mask, count in ways.items():
            for row in rows:
                nxt[mask & row] += count
        ways = nxt
    equal(ways.total(), 1 << ((width + 1) * bits))
    for x, y in product(range(m), repeat=2):
        pair = (1 << x) | (1 << y)
        accepted = sum(c for t, c in ways.items() if t & pair == pair)
        equal(accepted << (bits * pair.bit_count()), ways.total())
    return ways


def distributions(
    f: tuple[int, ...], p: int, r: int, j: int
) -> tuple[Fraction, Counter[int]]:
    """Count every successful seed and every vertex eligible as an endpoint."""
    outer = filters(r, p - 1 - j)
    inner = filters(p, j)
    pools = [sum(1 << x for x, z in enumerate(f) if z == a) for a in range(1 << r)]
    success = 0
    selectable: Counter[int] = Counter()
    for picked, mass in outer.items():
        groups = [s for z, s in enumerate(pools) if s and picked >> z & 1]
        for left, lmass in inner.items():
            for right, rmass in inner.items():
                weight = mass * lmass * rmass
                possible = sum(
                    s & (left | right)
                    for s in groups
                    if s & left and s & right and (s & (left | right)).bit_count() > 1
                )
                if possible:
                    success += weight
                selectable[possible] += weight
    equal(selectable.total(), outer.total() * inner.total() ** 2)
    return Fraction(success, selectable.total()), selectable


def check_map(f: tuple[int, ...], p: int, r: int) -> int:
    """Test success, then try every possible set of bad inputs per scale."""
    n = len(f)
    equal(n, 1 << p)
    shared = sum(c for c in Counter(f).values() if c > 1)
    best = Fraction()
    for j in range(p):
        rate, endpoint = distributions(f, p, r, j)
        best = max(best, rate)
        total = endpoint.total()
        for bad in range(1 << n):
            corrupt = sum(c for s, c in endpoint.items() if s & bad)
            require(n * corrupt <= 4 * bad.bit_count() * total, f, j, bad)
    require(16 * p * n * best >= shared, f)
    return p * (1 << n)


def main() -> None:
    """Exercise all maps 2 bits to 2 bits and 3 bits to 1 bit, among others."""
    maps = 0
    risks = 0
    for p, r in ((1, 1), (2, 2), (3, 1)):
        for f in product(range(1 << r), repeat=1 << p):
            risks += check_map(f, p, r)
            maps += 1
    print("Functions checked", maps)
    print("Map, scale and bad-set tests", risks)


if __name__ == "__main__":
    main()
