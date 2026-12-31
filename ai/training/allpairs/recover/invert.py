"""Invert joint signed counts without row IDs, boundaries or access to the rows."""

from __future__ import annotations

import operator
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

# The alphabet is positive. Zero means that a position is absent, used only
# when querying right-padded rows. It never occurs in the relative tables.
type Row = tuple[int, ...]
type Key = tuple[tuple[int, int], ...]


def normalize(key: Key) -> Key:
    """Combine coincident slots and translate the leftmost slot to zero."""
    positions = dict(key)
    if len(set(key)) != len(positions):
        return ()
    start = min(positions)
    return tuple((i - start, word) for i, word in sorted(positions.items()))


def events(row: Row, k: int) -> Iterator[Key]:
    """Emit one event per placement, storing each order of slots just once."""
    if not row or min(row) <= 0:
        raise ValueError("Expected a nonempty row of positive IDs")
    for width in range(1, min(k, len(row)) + 1):
        for slots in combinations(range(len(row)), width):
            yield tuple((i - slots[0], row[i]) for i in slots)


def observe(rows: Iterable[Row], k: int) -> Counter[Key]:
    """Discard every grouping after counting all translated patterns."""
    return Counter(key for row in rows for key in events(row, k))


class Counts:
    """Only the count table through k and quantities derived from it."""

    def __init__(self, counts: Counter[Key], k: int) -> None:
        """Derive alphabet, maximum length and bag size from the counts."""
        if k < 2 or any(len(key) > k or n <= 0 for key, n in counts.items()):
            raise ValueError("Expected valid counts through order k >= 2")
        self.counts = counts.copy()
        self.k = k
        self.vocab = sorted(key[0][1] for key in counts if len(key) == 1)
        self.length = max((key[-1][0] + 1 for key in counts), default=0)
        self.size = sum(n for key, n in counts.items() if len(key) == 1) - sum(
            n for key, n in counts.items() if len(key) == 2 and key[-1][0] == 1
        )

    def relative(self, key: Key) -> int:
        """Read an arbitrary ordering of the observed pattern."""
        if not key or any(word <= 0 for _, word in key):
            raise ValueError("Expected observed Masses only")
        canonical = normalize(key)
        if len(canonical) > self.k:
            raise ValueError("Beyond observation order")
        return self.counts[canonical]

    def absolute(self, key: Key) -> int:
        """Count rows satisfying a pattern fixed relative to their own start."""
        if not key:
            return self.size
        if min(pos for pos, _ in key) < 0 or len(set(key)) >= self.k:
            raise ValueError("Absolute positions require one spare relative slot")
        present = tuple((i, w) for i, w in key if w)
        if len(present) < len(key):
            # Once one position is absent, all later positions are absent too.
            gap = min(i for i, w in key if not w)
            if any(i >= gap for i, _ in present):
                return 0
            return self.absolute(present) - sum(
                self.absolute((*present, (gap, w))) for w in self.vocab
            )
        shifted = tuple((i + 1, w) for i, w in key)
        return sum(
            self.relative(((0, w), *key)) - self.relative(((0, w), *shifted))
            for w in self.vocab
        )

    def column(self, key: Key, pos: int) -> dict[int, int]:
        """Read the remaining distribution at one position, including absence."""
        return {
            word: n
            for word in [0, *self.vocab]
            if (n := self.absolute((*key, (pos, word))))
        }

    def select(self, key: Key = (), *, split: bool = False) -> tuple[Row, int]:
        """Read a unique row type or condition on a minority value and retry."""
        n = self.absolute(key)
        if n <= 0:
            raise ValueError("Empty selection")
        row = []
        for pos in range(self.length):
            options = self.column(key, pos)
            if len(options) > 1:
                if not split:
                    raise ValueError("Key fails to isolate one type")
                least = min(options.items(), key=operator.itemgetter(1, 0))
                if not 0 < least[1] <= n // 2:
                    raise ValueError("Invalid minority")
                return self.select((*key, (pos, least[0])), split=True)
            if sum(options.values()) != n:
                raise ValueError("Column total changed")
            word = next(iter(options))
            if not word:
                break
            row.append(word)
        return tuple(row), n

    def placed(self, key: Key) -> tuple[Row, int]:
        """Read a unique relative placement from its full signed extension counts."""
        n = self.relative(key)
        if n <= 0:
            raise ValueError("Unknown relative key")
        row = []
        for pos in range(1 - self.length, self.length):
            column = [
                (w, count)
                for w in self.vocab
                if (count := self.relative((*key, (pos, w))))
            ]
            if column:
                if len(column) != 1 or column[0][1] != n:
                    raise ValueError("Key fails to isolate one placement")
                row.append(column[0][0])
        return tuple(row), n

    def remove(self, row: Row, n: int) -> None:
        """Subtract all contributions, including overlapping translations."""
        for key in events(row, self.k):
            self.counts[key] -= n
            if self.counts[key] < 0:
                raise ValueError("Overdrawn count")
            if not self.counts[key]:
                del self.counts[key]
        self.size -= n

    def decode(self) -> Counter[Row]:
        """Find a row type using at most floor(log2(size)) conditions per step."""
        if self.size >= 2 ** (self.k - 1):
            raise ValueError("No universal guarantee at this order")
        result: Counter[Row] = Counter()
        while self.size:
            row, n = self.select(split=True)
            self.remove(row, n)
            result[row] += n
        if self.counts:
            raise ValueError("Unexpected remaining observations")
        return result
