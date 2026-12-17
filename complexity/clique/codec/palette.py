"""Parity colors and intervals in the tree of color histograms."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import starmap
from math import comb, prod
from typing import TYPE_CHECKING

from .digits import require

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Graph = tuple[int, ...]
type Histogram = tuple[int, ...]
MIN_LEVELS = 8
BLOCKS = 5
PENALTY = 8


def sample_size(k: int) -> int:
    """Give the number of omitted types marking a failed level."""
    return ((1 << k) + 2) // 3


def bad(h: Histogram) -> bool:
    """Test whether at least one third of all colors are missing."""
    return h.count(0) * 3 >= len(h)


def tag(color: int, j: int) -> int:
    """Pack row (1,b1,...,b_{j-1}) into an integer."""
    return (2 * color + 1) % (1 << j)


def colors(rows: Graph, k: int) -> tuple[int, ...]:
    """Compute b1,...,bk in GF(2) from b0 = 1 and b_{i+1} = A b_i."""
    current = (1 << len(rows)) - 1
    out = [0] * len(rows)
    for j in range(k):
        nxt = 0
        for i, row in enumerate(rows):
            if (row & current).bit_count() % 2:
                nxt |= 1 << i
                out[i] |= 1 << j
        current = nxt
    return tuple(out)


def histograms(labels: tuple[int, ...], k: int) -> Iterator[Histogram]:
    """Read the successive prefix multiplicities of a color vector."""
    for j in range(1, k + 1):
        q = 1 << j
        counts = Counter(x % q for x in labels)
        yield tuple(counts[i] for i in range(q))


def target(counts: Histogram) -> int:
    """Compute the required inner products of the next parity column."""
    high = len(counts) // 2
    out = 0
    for i in range(high):
        if counts[high + i] % 2:
            out ^= high + i
    return out


def _span(vectors: Iterable[int]) -> dict[int, int]:
    basis: dict[int, int] = {}
    for vector in vectors:
        x = vector
        while x and x.bit_length() in basis:
            x ^= basis[x.bit_length()]
        if x:
            basis[x.bit_length()] = x
    return basis


def ways(counts: Histogram, start: int, syndrome: int) -> int:
    """Count vector refinements after some prefix classes have been split."""
    basis = _span(2 * i + 1 for i in range(start, len(counts)) if counts[i])
    current = syndrome
    while current:
        pivot = basis.get(current.bit_length())
        if pivot is None:
            return 0
        current ^= pivot
    return 1 << (sum(counts[start:]) - len(basis))


def full(n: int, k: int) -> int:
    """Return the unscaled width of the tree before losses."""
    return 1 << (k * n - comb(k + 1, 2))


@lru_cache(maxsize=4096)
def damp(size: int, count: int) -> int:
    """Sum 8 to the power of the number of unused labels over all assignments."""
    return sum(
        comb(size, i) * (PENALTY - 1) ** i * (size - i) ** count
        for i in range(size + 1)
    )


def unit(k: int) -> int:
    """Scale the reverse tree so every failed assignment pays at least one unit."""
    return 1 << (3 * sample_size(k))


@dataclass(frozen=True, slots=True)
class Interval:
    """A half-open range, possibly cut short by the capacity of a parent."""

    start: int
    end: int
    multiplicity: int

    def scaled(self, top: int, bottom: int) -> Interval:
        """Scale both endpoints by one rational factor, rounding down."""
        return Interval(
            self.start * top // bottom, self.end * top // bottom, self.multiplicity
        )

    @property
    def width(self) -> int:
        """Number of integer slots."""
        return self.end - self.start


@dataclass(frozen=True, slots=True)
class Step:
    """Refine one level of the color tree by splitting its classes in order."""

    counts: Histogram
    k: int
    packing: bool

    def _missing(self, split: Histogram) -> int:
        idx = len(split)
        size = (1 << self.k) // (2 * len(self.counts))
        before = [
            (size, x) for i, z in enumerate(split) for x in (z, self.counts[i] - z)
        ]
        after = [(2 * size, x) for x in self.counts[idx:]]
        return prod(starmap(damp, before + after))

    def _slots(self, selected: Histogram, syndrome: int) -> int:
        j = len(self.counts).bit_length()
        remainder = (
            (self.k - j) * sum(self.counts) - comb(self.k + 1, 2) + comb(j + 1, 2)
        )
        h = ways(self.counts, len(selected), syndrome) << remainder
        if self.packing and h:
            return max(0, h * unit(self.k) - self._missing(selected))
        return h

    def choices(
        self, span: Interval, previous: Histogram, syndrome: int
    ) -> Iterator[tuple[int, int, Interval]]:
        """Distribute the parent's slots amongst multiplicity-weighted children."""
        a = span.start
        i = len(previous)
        count = self.counts[i]
        for z in range(count + 1):
            rhs = syndrome ^ ((2 * i + 1) if z % 2 else 0)
            weight = span.multiplicity * comb(count, z)
            slots = self._slots((*previous, z), rhs)
            b = min(span.end, a + weight * slots)
            if b > a:
                yield z, rhs, Interval(a, b, weight)
            if b == span.end:
                return
            a = b
        if span.width:
            raise ValueError("Insufficient child slots")


@dataclass(frozen=True, slots=True)
class Tree:
    """Index prescribed color histograms without enumerating all histograms."""

    n: int
    k: int
    packing: bool

    def root(self) -> Interval:
        """Compute the supply or demand at the root."""
        count = full(self.n, self.k)
        if self.packing:
            count = max(0, count * unit(self.k) - damp(1 << self.k, self.n))
        return Interval(0, count, 1)

    def leaf(
        self, *, path: Iterable[Histogram] = (), slot: int | None = None
    ) -> tuple[Histogram, Interval]:
        """Locate a good leaf by its histogram or by a slot in its interval."""
        span = self.root()
        if slot is not None:
            require(0 <= slot < span.end, "Slot outside tree")
        counts = (self.n,)
        levels = iter(path)
        for _ in range(self.k):
            layer = Step(counts, self.k, self.packing)
            goal = next(levels)[len(counts) :] if slot is None else ()
            rhs = target(counts)
            selected: Histogram = ()
            for i in range(len(counts)):
                for z, r, child in layer.choices(span, selected, rhs):
                    if (
                        z == goal[i]
                        if slot is None
                        else child.start <= slot < child.end
                    ):
                        selected = (*selected, z)
                        rhs = r
                        span = child
                        break
                else:
                    raise ValueError("Histogram has no allocated interval")
            counts = (
                tuple(c - z for c, z in zip(counts, selected, strict=True)) + selected
            )
            require(rhs == 0 and not bad(counts), "Unassigned color interval")
        return counts, span
