"""Store any simple graph up to an arbitrary permutation of its vertices.

The receiver knows the vertex count, walk length and anchor count. No rank,
permutation, basis or auxiliary table is shared between the two routines.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import cached_property
from math import comb
from typing import TYPE_CHECKING

from . import anchors, histogram
from .codec import validate
from .digits import Digit, bitset, require
from .distinct import Schedule, interval
from .matrix import Basis, bits, independent, permute, upper
from .palette import colors, full, tag
from .walks import fill

if TYPE_CHECKING:
    from .distinct import Labels, Span
    from .palette import Graph


def first_stop(labels: Labels, k: int) -> tuple[int, int]:
    """Return j and the coefficient word when the next column is dependent."""
    basis = Basis()
    basis.insert((1 << len(labels)) - 1)
    for j in range(1, k):
        vector = bitset(v for v, c in enumerate(labels) if c >> (j - 1) & 1)
        if not basis.insert(vector):
            return j, basis.solve(vector)
    return k, 0


def _order(labels: Labels, j: int, d: int) -> tuple[int, ...]:
    pivots, _ = independent(range(len(labels)), labels, j)
    chosen = set(pivots)
    rest = tuple(i for i in range(len(labels)) if i not in chosen)
    layout = anchors.layout(tuple(labels[i] for i in rest), d)
    return (*pivots, *(rest[i] for i in layout))


def _free(graph: Graph, j: int) -> Graph:
    return tuple(row >> j for row in graph[j:])


@dataclass(frozen=True)
class Section:
    """One of the disjoint ranges, indexed by first dependent column."""

    n: int
    j: int
    failed: bool
    d: int
    price: int
    places: int

    @property
    def size(self) -> int:
        """Include the j-bit coefficient when required."""
        return self.places << (self.j if self.failed else 0)

    def _tree(self, request: Labels | int) -> tuple[Span, Labels]:
        length = self.j - 1
        schedule = Schedule({}, 0, full(self.n, length))
        return interval(self.n, length, schedule, (), request)

    def _profiles(self, labels: Labels, order: tuple[int, ...]) -> anchors.Profiles:
        sizes = Counter(labels[i] for i in order[self.j + self.d :])
        return anchors.Profiles(self.d, tuple(sizes.values()))

    def save(self, graph: Graph, labels: Labels) -> tuple[int, tuple[int, ...]]:
        """Return an index inside one coefficient range, and a test witness."""
        mask = (1 << (self.j - int(self.failed))) - 1
        ranked = sorted(range(self.n), key=lambda i: labels[i] & mask)
        prefix = tuple(labels[i] & mask for i in ranked)
        order = _order(prefix, self.j, self.d)
        witness = tuple(ranked[i] for i in order)
        free = _free(permute(graph, witness), self.j)
        if not self.price:
            head = histogram.encode(prefix, self.j - int(self.failed))
            raw = bits(free, upper(len(free)))
            return head.then(raw).value, witness
        span, _ = self._tree(prefix)
        digit, inner = self._profiles(prefix, order).encode(free)
        require(digit.size <= self.price * span.width, "Early allocation too short")
        tail = tuple(witness[i + self.j] for i in inner)
        return span.start * self.price + digit.value, witness[: self.j] + tail

    def load(self, code: int) -> Graph:
        """Recover the exact walk labels and the induced nonpivot graph."""
        coeff, value = divmod(code, self.places)
        if self.price:
            span, prefix = self._tree(value // self.price)
            order = _order(prefix, self.j, self.d)
            body = self._profiles(prefix, order).decode(value - span.start * self.price)
            edges = bits(body, upper(len(body))).value
        else:
            head, edges = divmod(value, 1 << comb(self.n - self.j, 2))
            prefix = histogram.decode(self.n, self.j - int(self.failed), head)
            order = _order(prefix, self.j, 0)
        labels = tuple(prefix[i] for i in order)
        if self.failed:
            labels = tuple(
                c | (((tag(c, self.j) & coeff).bit_count() % 2) << (self.j - 1))
                for c in labels
            )
        return fill(labels, self.j, edges)


@dataclass(frozen=True)
class Storage:
    """Use at most k steps, with d anchors available on an early stop."""

    n: int = 100
    k: int = 16
    d: int = 9

    def __post_init__(self) -> None:
        """Check the shared parameters."""
        require(1 <= self.k <= self.n and 0 <= self.d <= self.n, "Invalid parameters")

    def _section(self, j: int) -> Section:
        failed = j < self.k
        size = histogram.count(self.n, j - int(failed)) << comb(self.n - j, 2)
        if failed:
            d = min(self.d, self.n - j)
            price = anchors.price(self.n, j, d)
            cheaper = full(self.n, j - 1) * price
            if cheaper < size:
                return Section(self.n, j, failed, d, price, cheaper)
        return Section(self.n, j, failed, 0, 0, size)

    @cached_property
    def sections(self) -> tuple[Section, ...]:
        """List the disjoint ranges in the order used by both endpoints."""
        return tuple(self._section(j) for j in range(1, self.k + 1))

    @property
    def size(self) -> int:
        """Count the allocated indices, including any gaps."""
        return sum(s.size for s in self.sections)

    def save(self, graph: Graph) -> tuple[Digit, tuple[int, ...]]:
        """Transmit only the integer. The permutation witnesses the round trip."""
        validate(graph)
        require(len(graph) == self.n, "Wrong vertex count")
        labels = colors(graph, self.k)
        j, coeff = first_stop(labels, self.k)
        offset = sum(section.size for section in self.sections[: j - 1])
        region = self.sections[j - 1]
        code, order = region.save(graph, labels)
        require(0 <= code < region.places, "Outside the allocated range")
        return Digit(offset + coeff * region.places + code, self.size), order

    def load(self, value: int) -> Graph:
        """Rebuild the graph in the order chosen by the sender."""
        require(value >= 0, "Negative graph code")
        for region in self.sections:
            if value < region.size:
                return region.load(value)
            value -= region.size
        raise ValueError("Outside graph code range")
