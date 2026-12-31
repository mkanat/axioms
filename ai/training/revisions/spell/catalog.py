"""Search the earlier and later spellings, preserving case, spacing and frequencies."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped

if TYPE_CHECKING:
    from mmap import mmap
    from pathlib import Path

BLOCK = 128


def data(path: Path) -> mmap | bytes:
    """Also accept empty tables, for example from a very small collection."""
    return mapped(path) if path.stat().st_size else b""


class Table:
    """Look up a key or the most frequent row with a given prefix."""

    def __init__(self, folder: Path, name: str) -> None:
        """Save the winning index in each consecutive block for fast majority lookup."""
        self.text = data(folder / (name + ".tsv"))
        self.offsets = memoryview(data(folder / (name + ".idx"))).cast("Q")
        self.n = memoryview(data(folder / (name + ".n"))).cast("I")
        if (
            len(self.offsets) != len(self.n) + 1
            or self.offsets[0]
            or self.offsets[-1] != len(self.text)
        ):
            raise ValueError("Invalid table lengths")
        self.all = range(len(self.n))
        self.best = [
            max(self.all[i : i + BLOCK], key=self.n.__getitem__)
            for i in range(0, len(self.n), BLOCK)
        ]
        self.best_for = lru_cache(maxsize=65536)(self._best_for)
        self.frequency = lru_cache(maxsize=65536)(self._frequency)

    def line(self, i: int) -> str:
        """Read one full matched entry."""
        return self.text[self.offsets[i] : self.offsets[i + 1] - 1].decode()

    def _best_for(self, prefix: str) -> tuple[str, int]:
        b = prefix.encode()
        n = len(b)

        def first(i: int) -> bytes:
            p = self.offsets[i]
            return self.text[p : p + n]

        a = bisect_left(self.all, b, key=first)
        z = bisect_right(self.all, b, lo=a, key=first)
        if a >= z:
            return "", 0
        left, right = (a + BLOCK - 1) // BLOCK, z // BLOCK
        if left >= right:
            winner = max(self.all[a:z], key=self.n.__getitem__)
        else:
            # Source order in a tie is the UTF-8 order within the range.
            possibilities = [
                *self.all[a : left * BLOCK],
                *self.best[left:right],
                *self.all[right * BLOCK : z],
            ]
            winner = max(possibilities, key=self.n.__getitem__)
        if not self.n[winner]:
            return "", 0
        return self.line(winner).split("\t")[-2 if "\t" in prefix else 0], self.n[
            winner
        ]

    def _frequency(self, key: str) -> int:
        code = (key + "\t").encode()

        def before(i: int) -> bytes:
            start = self.offsets[i]
            return self.text[start : start + len(code)]

        item = bisect_left(self.all, code, key=before)
        return self.n[item] if item < len(self.n) and before(item) == code else 0

    def both(self, word: str) -> tuple[int, int]:
        """Return old and new totals for one word from the counts table."""
        code = (word + "\t").encode()

        def before(i: int) -> bytes:
            start = self.offsets[i]
            return self.text[start : start + len(code)]

        item = bisect_left(self.all, code, key=before)
        if item < len(self.n) and before(item) == code:
            return int(self.line(item).split("\t")[1]), self.n[item]
        return 0, 0
