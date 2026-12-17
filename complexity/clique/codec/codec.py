"""Global integer intervals for graph compression and message packing.

A graph is a tuple of symmetric, loopless adjacency bit masks with low bit
first. The number of vertices is shared by encoder and decoder. Arithmetic uses
integers throughout. Sizes refer to counts of indices, before rounding bits.
"""

from __future__ import annotations

from math import comb, factorial
from typing import TYPE_CHECKING

from .digits import Digit, require
from .exceptional import Exceptional, capacity, histogram_at, histogram_index
from .matrix import bits, mirror, permute, unpack, upper
from .palette import (
    BLOCKS,
    MIN_LEVELS,
    Tree,
    bad,
    colors,
    histograms,
    sample_size,
    unit,
)
from .regular import Regular, order

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .palette import Graph, Histogram, Interval

SPACING = 3
BASE = 1 << MIN_LEVELS


def min_support(k: int) -> int:
    """Give the guaranteed number of nonempty target classes in any block."""
    return ((1 << k) - sample_size(k) + 1) // BLOCKS


def level(n: int) -> int:
    """Choose a palette with a uniform tie bound strictly below one."""
    k = max(MIN_LEVELS, n.bit_length() - 1 - SPACING)
    while comb(n, 2) >= 1 << min_support(k):
        k += 1
    return k


class Scale:
    """Rounded intervals for the good part of either code."""

    def __init__(self, n: int, k: int, *, packing: bool) -> None:
        """Set the root width and the rational weights in exact integers."""
        self.tree = Tree(n, k, packing)
        width = self.tree.root().width
        z = 1 << min_support(k)
        pairs = comb(n, 2)
        free = 1 << (pairs - k * n + comb(k + 1, 2))
        require(z > pairs, "Tie bound exceeds available capacity")
        self.top = free * (z - pairs if packing else z)
        self.bottom = factorial(n) * (z * unit(k) if packing else z - pairs)
        self.size = width * self.top // self.bottom

    def read(self, code: int) -> tuple[Histogram, int]:
        """Find the unique nonempty scaled leaf holding a given index."""
        require(0 <= code < self.size, "Code not in regular range")
        slot = ((code + 1) * self.bottom - 1) // self.top
        counts, span = self.tree.leaf(slot=slot)
        return counts, code - span.scaled(self.top, self.bottom).start

    def find(self, path: Iterable[Histogram]) -> Interval:
        """Locate the scaled interval of an actual histogram."""
        _, span = self.tree.leaf(path=path)
        return span.scaled(self.top, self.bottom)


def _early(
    graph: Graph, labels: tuple[int, ...], path: list[Histogram], start: int
) -> tuple[int, tuple[int, ...]]:
    n = len(graph)
    for j, counts in enumerate(path, 1):
        total, size = capacity(n, j)
        if bad(counts):
            ordered = tuple(sorted(range(n), key=lambda i: labels[i] % (1 << j)))
            body, inner = Exceptional(counts).encode(permute(graph, ordered))
            h = histogram_index(counts)
            require(body.size <= size * h.width, "Exceptional allocation too small")
            return start + h.start * size + body.value, tuple(ordered[x] for x in inner)
        start += total * size
    raise ValueError("All prefixes were regular")


def codes(n: int) -> int:
    """Count all indices of the fixed-length graph code, including any holes."""
    require(n >= 0, "Negative size")
    if n < BASE:
        return 1 << comb(n, 2)
    k = level(n)
    return Scale(n, k, packing=False).size + sum(
        a * b for a, b in (capacity(n, j) for j in range(1, k + 1))
    )


def validate(graph: Graph) -> None:
    """Check that the bit masks encode a simple undirected graph."""
    n = len(graph)
    require(all(0 <= row < 1 << n for row in graph), "Vertex outside range")
    half = [x & y for x, y in zip(graph, upper(n), strict=True)]
    require(tuple(mirror(half)) == graph, "Not a loopless undirected graph")


def compress(graph: Graph) -> tuple[Digit, tuple[int, ...]]:
    """Return the graph code plus a permutation witnessing correctness.

    Only the integer in the digit is transmitted. The decoder can compute its
    space bound using n and never sees the auxiliary permutation.
    """
    validate(graph)
    n = len(graph)
    if n < BASE:
        return bits(graph, upper(n)), tuple(range(n))
    k = level(n)
    scale = Scale(n, k, packing=False)
    total = codes(n)
    labels = colors(graph, k)
    path = list(histograms(labels, k))
    if bad(path[-1]):
        x, p = _early(graph, labels, path, scale.size)
        return Digit(x, total), p
    sequence = order(graph, labels, k)
    leaf = scale.find(path)
    body = Regular(path[-1], strict=False).encode(permute(graph, sequence))
    require(body.size <= leaf.width, "Regular allocation too small")
    return Digit(leaf.start + body.value, total), sequence


def decompress(n: int, value: int) -> Graph:
    """Decode a compressed graph. Unassigned indices may raise ValueError."""
    require(n >= 0 and value >= 0, "Negative parameter")
    if n < BASE:
        return tuple(mirror(unpack(value, upper(n))))
    k = level(n)
    scale = Scale(n, k, packing=False)
    if value < scale.size:
        counts, index = scale.read(value)
        return Regular(counts, strict=False).decode(index)
    value -= scale.size
    for j in range(1, k + 1):
        count, size = capacity(n, j)
        if value < count * size:
            entries, h = histogram_at(n, j, value // size)
            return Exceptional(entries).decode(value - h.start * size)
        value -= count * size
    raise ValueError("Integer outside code space")


def messages(n: int) -> int:
    """Count messages guaranteed to survive an arbitrary vertex permutation."""
    require(n >= 0, "Negative size")
    return max(1, Scale(n, level(n), packing=True).size) if n >= BASE else 1


def send(n: int, value: int) -> Graph:
    """Encode one message in the isomorphism class of a graph."""
    count = messages(n)
    require(0 <= value < count, "Message outside range")
    if count == 1:
        return (0,) * n
    k = level(n)
    counts, index = Scale(n, k, packing=True).read(value)
    return Regular(counts, strict=True).decode(index)


def receive(graph: Graph) -> int:
    """Recover a message from any relabeling of a graph returned by send."""
    validate(graph)
    n = len(graph)
    if messages(n) == 1:
        return 0
    k = level(n)
    scale = Scale(n, k, packing=True)
    labels = colors(graph, k)
    counts = list(histograms(labels, k))
    span = scale.find(counts)
    normal = permute(graph, order(graph, labels, k))
    body = Regular(counts[-1], strict=True).encode(normal)
    require(body.value < span.width, "Unassigned graph")
    return span.start + body.value
