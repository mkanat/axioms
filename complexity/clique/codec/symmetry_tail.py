"""Additive reserves for early stops and five or more nonsingleton vertices."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, perm, prod
from typing import TYPE_CHECKING

from . import symmetry
from .digits import bitset, ones
from .matrix import Basis

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .joint_degrees import System
    from .symmetry import Block, Cycles

RANK = 3
MIN_VERTICES = 7
SMALL_STOP = 2


@lru_cache(maxsize=8192)
def _stirling(size: int, limit: int) -> tuple[int, ...]:
    row = [1] + [0] * limit
    for _ in range(size):
        row = [0, *(row[i - 1] + i * row[i] for i in range(1, limit + 1))]
    return tuple(row)


def words(blocks: tuple[tuple[int, int], ...], limit: int) -> int:
    """Count unrestricted extensions leaving at most limit distinct words."""
    counts = [1]
    for size, width in blocks:
        q = 1 << width
        terms = _stirling(size, min(limit, size, q))
        result = [0] * min(limit + 1, len(counts) + len(terms) - 1)
        for i, part in enumerate(terms):
            if part:
                choices = part * perm(q, i)
                for j, x in enumerate(counts[: limit - i + 1]):
                    result[i + j] += choices * x
        counts = result
    return sum(counts)


@lru_cache(maxsize=4096)
def stop_price(n: int, j: int) -> int:
    """Bound the conditional symmetry sum in units of one completed table."""
    g = symmetry.permutations(n)
    if j <= SMALL_STOP:
        g = min(g, (1 << j) + ((g << (j + 5)) + (1 << n) - 1) // (1 << n))
    return g << comb(n - j, 2)


def early(test: System, k: int) -> int:
    """Pay for all future raw words that could finish with too few classes."""
    j = test.k
    parts = Counter((x, test.free >> i & 1) for i, x in enumerate(test.answers))
    amount = 0
    for end in range(max(j, len(parts)), k):
        blocks = tuple((size, end - j + extra) for (_, extra), size in parts.items())
        amount += stop_price(test.n, end) * words(blocks, end)
    return amount


@lru_cache(maxsize=8192)
def potential(n: int, k: int, j: int, t: int) -> Fraction:
    """Reserve for one set of equalities of rank t modulo the current probes."""
    amount = Fraction(1, 1 << (t * (k + 1 - j)))
    for i in range(j, k):
        amount *= 1 + Fraction(1 << (k + i + 2 * RANK), 1 << n)
    return amount


def root(n: int, k: int) -> Fraction:
    """Net lower width at the root, in units of named graphs."""
    stops = sum(stop_price(n, j) * words(((n, j),), j) for j in range(1, k))
    flats = 10 * comb(n, 5) + 15 * comb(n, 6)
    loss = (flats * symmetry.permutations(n)) << comb(n, 2)
    return symmetry.root(n) - stops - loss * potential(n, k, 1, RANK)


def _configurations(groups: Cycles) -> Iterator[tuple[Block, int]]:
    choices = range(len(groups))
    for ids in product(choices, repeat=2):
        yield _pick(groups, ids, (3, 2))
    for ids in combinations_with_replacement(choices, RANK):
        rows, count = _pick(groups, ids, (2, 2, 2))
        yield rows, count // prod(factorial(v) for v in Counter(ids).values())


def _pick(groups: Cycles, ids: Block, sizes: Block) -> tuple[Block, int]:
    used: Counter[int] = Counter()
    equalities = []
    weight = 1
    for i, s in zip(ids, sizes, strict=True):
        start = used[i]
        if len(groups[i]) < start + s:
            return (), 0
        weight *= comb(len(groups[i]) - start, s)
        block = groups[i][start : start + s]
        equalities.extend((1 << block[0]) | (1 << v) for v in block[1:])
        used[i] += s
    return tuple(equalities), weight


def _dimension(columns: Block, target: int) -> int:
    space = Basis()
    for column in columns:
        space.insert(column)
    return 0 if space.reduce(target)[0] else 1 << (len(columns) - len(space.pivots))


def _parities(rows: Block, x: int) -> int:
    return bitset(i for i, r in enumerate(rows) if (r & x).bit_count() % 2)


class Next:
    """The affine restrictions on the pending answer, in vertex coordinates."""

    def __init__(self, test: System) -> None:
        """Read the alternating Gram target and the bits prescribed so far."""
        self.test = test
        self.probes = tuple(
            bitset(i for i, r in enumerate(test.rows) if r >> b & 1)
            for b in range(test.k)
        )
        self.observed = (
            bitset(i for i, t in enumerate(test.answers) if t >> (test.k - 1) & 1)
            & ~test.free
        )
        self.rhs = 0
        for i in ones(self.probes[-1]):
            self.rhs ^= test.answers[i] % (1 << (test.k - 1))

    def counts(self, ties: Block, *, last: bool) -> tuple[int, int, int]:
        """Compute rank, surviving answers and the subset risking a rank drop."""
        checks = self.probes + ties
        basis = Basis()
        span = tuple(c for c in checks if basis.insert(c))
        t = len(span) - len(self.probes)
        columns = tuple(_parities(checks, 1 << v) for v in ones(self.test.free))
        count = _dimension(columns, self.rhs ^ _parities(checks, self.observed))
        if last or not count:
            return t, count, 0
        shift = len(checks)
        restricted = tuple(
            _parities(checks, c) | ((c & ~self.test.free) << shift) for c in span
        )
        risk = _dimension(restricted, self.rhs | (self.observed << shift))
        return t, count, risk


def tail(test: System, k: int) -> Fraction:
    """Sum the reserves over distinct ways to tie three disjoint pairs or a triple and pair."""
    groups = symmetry.classes(test)
    n, j = test.n, test.k
    total = Fraction(0)
    if sum(map(len, groups)) <= symmetry.LIMIT:
        return total
    step = Next(test)
    for ties, ways in _configurations(groups):
        if ways:
            t, count, risk = step.counts(ties, last=j == k)
            total += ways * count * potential(n, k, j + 1, t)
            total += ways * risk * potential(n, k, j + 1, max(0, t - 1))
    return (symmetry.permutations(n) << comb(n - j, 2)) * total
