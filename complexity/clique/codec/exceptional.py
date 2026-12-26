"""Fallback code for the first level missing many colors."""

from __future__ import annotations

from collections import Counter
from math import comb, factorial
from typing import TYPE_CHECKING

from .digits import (
    join,
    multiset,
    ones,
    require,
    restore,
    restore_multiset,
    split,
    subset,
)
from .matrix import bits, independent, mirror, permute, residual, unpack, upper
from .palette import Interval, bad, sample_size

if TYPE_CHECKING:
    from .digits import (
        Digit,
    )
    from .palette import Graph, Histogram


def anchors(n: int) -> int:
    """Give enough anchor bits for at least n squared different signatures."""
    return 2 * (n - 1).bit_length()


def capacity(n: int, j: int) -> tuple[int, int]:
    """Allocate slots per possible missing set and word in the remaining colors."""
    q, a = 1 << j, sample_size(j)
    words = comb(q, a) * (q - a) ** n
    return words, (1 << (comb(n, 2) - j * n + j * j + 1)) * n ** (
        j + anchors(n)
    ) // factorial(n) + 1


def _words(
    n: int, allowed: tuple[int, ...], hist: Histogram, lo: int, slot: int | None
) -> tuple[Histogram, Interval]:
    remaining = n
    weight = 1
    counts = list(hist)
    for i, c in enumerate(allowed):
        after = len(allowed) - i - 1
        for z in range(remaining + 1):
            ways = weight * comb(remaining, z)
            end = lo + ways * after ** (remaining - z)
            if (slot is None and counts[c] == z) or (slot is not None and slot < end):
                counts[c] = z
                weight = ways
                remaining -= z
                break
            lo = end
    require(remaining == 0, "Inconsistent histogram")
    return tuple(counts), Interval(lo, lo + weight, weight)


def _allowed(q: int, missing: tuple[int, ...]) -> tuple[int, ...]:
    excluded = set(missing)
    return tuple(c for c in range(q) if c not in excluded)


def histogram_index(counts: Histogram) -> Interval:
    """Rank a missing subset and then the histogram of all remaining colors."""
    q = len(counts)
    a = sample_size(q.bit_length() - 1)
    missing = tuple(i for i, x in enumerate(counts) if not x)[:a]
    require(len(missing) == a, "Missing set too small")
    n = sum(counts)
    lo = subset(q, missing).value * (q - a) ** n
    return _words(n, _allowed(q, missing), counts, lo, None)[1]


def histogram_at(n: int, j: int, slot: int) -> tuple[Histogram, Interval]:
    """Find the missing set and histogram whose scaled interval contains a word."""
    q, a = 1 << j, sample_size(j)
    span = (q - a) ** n
    index = slot // span
    missing = restore(q, a, index)
    return _words(n, _allowed(q, missing), (0,) * q, index * span, slot)


class Exceptional:
    """A deterministic allocation of pivot, anchor and remaining vertex positions."""

    def __init__(self, counts: Histogram) -> None:
        """Leave cross edges to selected independent rows implicit."""
        require(bad(counts), "Expected an exceptional histogram")
        n = sum(counts)
        j = len(counts).bit_length() - 1
        labels = tuple(c for c, r in enumerate(counts) for _ in range(r))
        pivots, self.basis = independent(range(n), labels, j)
        used = set(pivots)
        rest = tuple(i for i in range(n) if i not in used)
        self.k = j
        self.d = anchors(n)
        self.stop = j + self.d
        require(self.stop <= n, "Not enough anchor positions")
        self.reorder = pivots + rest
        self.tags = tuple(labels[x] for x in self.reorder)
        self.sizes = Counter(self.tags[self.stop :])
        self.masks = (
            upper(j)
            + tuple(x << j for x in upper(self.d))
            + tuple(x << self.stop for x in upper(n - self.stop))
        )
        self.radices = [1 << sum(x.bit_count() for x in self.masks)]
        self.radices.extend(comb((1 << self.d) + r - 1, r) for r in self.sizes.values())

    def encode(self, sorted_graph: Graph) -> tuple[Digit, tuple[int, ...]]:
        """Return the local rank and the chosen order within a color-sorted graph."""
        graph = permute(sorted_graph, self.reorder)
        signature = [(x >> self.k) % (1 << self.d) for x in graph]
        tail = sorted(
            range(self.stop, len(graph)), key=lambda i: (self.tags[i], signature[i])
        )
        order = (*range(self.stop), *tail)
        internal = bits(permute(graph, order), self.masks)
        index = 0
        digits = [internal]
        for r in self.sizes.values():
            digits.append(
                multiset(1 << self.d, [signature[i] for i in tail[index : index + r]])
            )
            index += r
        return join(digits), tuple(self.reorder[i] for i in order)

    def decode(self, index: int) -> Graph:
        """Recover the signatures, then the edges to the pivot vertices."""
        digits = split(index, self.radices)
        half = unpack(digits[0], self.masks)
        v = self.stop
        for s, r in zip(digits[1:], self.sizes.values(), strict=True):
            for sig in restore_multiset(1 << self.d, r, s):
                half[v] |= sig << self.k
                v += 1
        rows = mirror(half)
        for i in range(self.k, len(rows)):
            code = self.basis.solve(residual(rows, self.tags, self.k, i))
            for x in ones(code):
                rows[i] |= 1 << x
                rows[x] |= 1 << i
        return tuple(rows)
