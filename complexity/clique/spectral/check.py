"""Independent checks of the spectral filter, its costs, and both decoding stages."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial, prod
from random import Random
from typing import TYPE_CHECKING

from complexity.clique.codec.digits import require
from complexity.clique.codec.matrix import mirror, permute, unpack, upper

from .codec import compress, decompress
from .integer import decode, encode, mass, push
from .witness import GRID, direction, energy, maximum, norm2, shifted

if TYPE_CHECKING:
    from complexity.clique.codec.palette import Graph

    from .witness import Vector


def _check(ok: object) -> None:
    require(bool(ok), "Independent verification failed")


def weights() -> None:
    """Check the infinite-series calculation up to a geometric tail."""
    table = []
    for shift in range(GRID):
        total = Fraction(0)
        for i in range(-8, 9):
            y = GRID * i + shift
            h, r = divmod(y * y, 512)
            weight = Fraction(1024 - r, 1024 << h)
            total += weight
            scaled = weight * 1024
            _check(mass(y, 1024) - 1 < scaled <= mass(y, 1024))
        table.append(total)
    _check(max(table) == Fraction(6858758819835, 2199023255552))
    _check(max(table) + Fraction(1, 2**24) < Fraction(25, 8))
    _check(25**20 < 8**20 * 2**33)
    two = 2
    _check(sum(Fraction(7, 10) ** i / factorial(i) for i in range(4)) > two)
    price = Fraction(33, 20) + Fraction(3, 4) + Fraction(43, 1024) + Fraction(5, 128)
    retained = 1 - Fraction(129 * 43, 128 * 384)
    slope = Fraction(887, 1000)
    _check(retained >= slope)
    margin = slope**2 * Fraction(5, 14) - price / 9
    _check(margin > Fraction(1, 256))
    print(f"central sum at most {max(table)}, asymptotic margin at least {margin}")


def arithmetic() -> None:
    """Compare the encoder with explicit enumeration of remainders."""
    count = 0
    for whole in range(1, 13):
        for start in range(whole):
            for length in range(1, whole - start + 1):
                for x in range(101):
                    y = push(x, start, length, whole)
                    q, r = divmod(y, whole)
                    _check(start <= r < start + length)
                    _check(q * length + r - start == x)
                    _check(y * length <= (x + length) * whole)
                    count += 1
    print(f"integer transitions {count}")


def _terms(graph: Graph, sign: int, k: int) -> tuple[int, ...]:
    """Expand a leading principal determinant by the permutation formula."""
    coeff = [0] * (k + 1)
    for p in permutations(range(k)):
        inversions = sum(p[i] > p[j] for i, j in combinations(range(k), 2))
        diag = sum(i == j for i, j in enumerate(p))
        off = prod(
            sign * (1 - 2 * (graph[i] >> j & 1)) for i, j in enumerate(p) if i != j
        )
        coeff[diag] += (-1) ** inversions * off
    return tuple(coeff)


def _reference(graph: Graph, sign: int) -> int:
    polys = [_terms(graph, sign, k) for k in range(1, len(graph) + 1)]
    last = 0
    for c in range(len(graph) + 1):
        passes = all(sum(a * c**i for i, a in enumerate(p)) > 0 for p in polys)
        vec = direction(graph, sign, c)
        _check(passes == (vec is None))
        if vec is not None:
            _check(energy(graph, sign, vec) >= c * norm2(vec) > -1)
            _check(norm2(vec) > 0)
            last = c
    return last


def _clique(graph: Graph) -> int:
    return max(
        s.bit_count()
        for s in range(1 << len(graph))
        if all(
            not (s >> i & 1) or (row | (1 << i)) & s == s for i, row in enumerate(graph)
        )
    )


def _round(graph: Graph, sign: int, vec: Vector) -> None:
    """Check rounding against exact squares without repeating the floor formula."""
    for s, w in enumerate(shifted(vec)):
        _check(norm2(w) > 0)
        for u, y in zip(vec, w, strict=True):
            _check(y % GRID == s)
            mid = 3 * len(graph) * (GRID * u) * abs(GRID * u)
            _check(2 * norm2(vec) * (y - 8) * abs(y - 8) <= mid)
            _check(mid < 2 * norm2(vec) * (y + 8) * abs(y + 8))
        b, x = encode(graph, sign, w)
        _check(decode(len(graph), sign, s, b, x) == graph)


def small() -> None:
    """Test every labeled graph on one through five vertices."""
    count = 0
    for n in range(1, 6):
        for idx in range(1 << comb(n, 2)):
            g = tuple(mirror(unpack(idx, upper(n))))
            best = maximum(g, 0)
            if best is None:
                raise AssertionError
            sign, value, vec = best
            _check(value == max(_reference(g, s) for s in (-1, 1)))
            _check(energy(g, sign, vec) >= value * norm2(vec))
            _check(value >= _clique(g) - 1)
            _round(g, sign, vec)
            for t in range(n + 2):
                data, order = compress(g, t)
                expected = None if t > n else (permute(g, order), t)
                _check(decompress(data) == expected)
            count += 1
    print(f"graphs {count}, signed quotients {2 * count}, rounded codes {GRID * count}")


def examples() -> None:
    """Exercise all three branches on tied signatures, dense graphs, and noise."""
    n = 100
    rng = Random(23)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducibility
    complete = tuple((1 << n) - 1 - (1 << i) for i in range(n))
    bipartite = tuple(
        ((1 << (n // 2)) - 1) << (n // 2 if i < n // 2 else 0) for i in range(n)
    )
    noise = tuple(mirror([rng.getrandbits(i) for i in range(n)]))
    threshold = 30
    planted = tuple(
        row | ((1 << 30) - 1 - (1 << i)) if i < threshold else row
        for i, row in enumerate(noise)
    )
    order = tuple(rng.sample(range(n), n))
    for name, g, t, kind in (
        ("complete", complete, 30, "11"),
        ("empty", (0,) * n, 30, "11"),
        ("bipartite", permute(bipartite, order), 30, "11"),
        ("boundary", complete, n, "11"),
        ("noise", noise, 30, "11"),
        ("filtered", noise, 54, "0"),
        ("planted", permute(planted, order), 30, "11"),
        ("raw", noise, 20, "10"),
    ):
        code, witness = compress(g, t)
        _check(code[:2] == kind)
        _check(decompress(code) == (None if kind == "0" else (permute(g, witness), t)))
        print(f"{name:>12}  v={n} t={t:3} {len(code):4} bits")


if __name__ == "__main__":
    weights()
    arithmetic()
    small()
    examples()
