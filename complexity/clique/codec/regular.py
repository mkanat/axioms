"""Index and reconstruct graphs with a prescribed sufficiently full palette."""

from __future__ import annotations

from itertools import accumulate, chain
from math import prod
from typing import TYPE_CHECKING

from .digits import join, require, split
from .matrix import bits, frame, regions, unpack
from .palette import BLOCKS, bad
from .profiles import Book

if TYPE_CHECKING:
    from .digits import Digit
    from .palette import Graph, Histogram
    from .profiles import Profile, Row


def order(graph: Graph, labels: tuple[int, ...], k: int) -> tuple[int, ...]:
    """Order vertices by color and degree profile, breaking ties by input index."""
    colors = [0] * (1 << k)
    for i, c in enumerate(labels):
        colors[c] |= 1 << i
    owners = regions(labels, k)
    groups = [
        tuple(x for c, x in enumerate(colors) if x and owners[c] == b)
        for b in range(BLOCKS)
    ]

    def key(i: int) -> tuple[int, Profile]:
        target = groups[(owners[labels[i]] + 1) % BLOCKS]
        return labels[i], tuple((graph[i] & x).bit_count() for x in target)

    return tuple(sorted(range(len(graph)), key=key))


class Regular:
    """A local code space for one histogram. Indices refer to sorted rows."""

    def __init__(self, counts: Histogram, *, strict: bool) -> None:
        """Construct one set of counting tables per color and a parity basis."""
        require(not bad(counts), "Too many colors missing")
        k = len(counts).bit_length() - 1
        self.counts = counts
        self.offsets = list(accumulate(counts, initial=0))
        self.labels = tuple(c for c, n in enumerate(counts) for _ in range(n))
        self.system = frame(self.labels, k)
        self.neighbors = [
            [
                c
                for c, m in enumerate(counts)
                if m and self.system.owners[c] == (b + 1) % BLOCKS
            ]
            for b in range(BLOCKS)
        ]
        sizes = [tuple(counts[c] for c in group) for group in self.neighbors]
        self.books = [
            Book(sizes[self.system.owners[c]], m, strict=strict)
            for c, m in enumerate(counts)
        ]
        self.radices = [1 << sum(m.bit_count() for m in self.system.masks)]
        self.radices.extend(b.size for b in self.books)
        self.size = prod(self.radices)

    def _ranges(self, c: int) -> range:
        return range(self.offsets[c], self.offsets[c + 1])

    def _rows(self, graph: Graph, c: int) -> list[Row]:
        targets = self.neighbors[self.system.owners[c]]
        return [
            tuple(
                (graph[v] >> self.offsets[j]) % (1 << self.counts[j]) for j in targets
            )
            for v in self._ranges(c)
        ]

    def encode(self, graph: Graph) -> Digit:
        """Encode a graph already permuted to the prescribed order."""
        free = bits(graph, self.system.masks)
        profiles = (b.encode(self._rows(graph, c)) for c, b in enumerate(self.books))
        return join(chain([free], profiles))

    def decode(self, index: int) -> Graph:
        """Choose all profile edges first and solve for the rest."""
        digits = split(index, self.radices)
        half = unpack(digits[0], self.system.masks)
        for c, book in enumerate(self.books):
            targets = self.neighbors[self.system.owners[c]]
            for i, row in zip(self._ranges(c), book.decode(digits[c + 1]), strict=True):
                for j, bits_j in zip(targets, row, strict=True):
                    half[i] |= bits_j << self.offsets[j]
        return self.system.finish(half)
