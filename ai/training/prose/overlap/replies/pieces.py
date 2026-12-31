"""Recover shorter Collections of complete emitted sixes, including new replies."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.pairs.audit import complete
from ai.training.prose.overlap.pieces import extent
from ai.training.prose.overlap.replies.exposure import replies

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from io import BufferedReader
    from pathlib import Path

    from ai.training.prose.overlap.audit import Records
    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger


def reader(stream: BufferedReader) -> Callable[[int], int]:
    """Read random uint32 values with at most 64 MiB of cached pages."""

    @lru_cache(maxsize=16_384)
    def page(index: int) -> memoryview[int]:
        stream.seek(index * 4096)
        return memoryview(stream.read(4096)).cast("I")

    return lambda offset: page(offset // 1024)[offset % 1024]


class Pieces:
    """Use exact two- and three-position lookups for unsupplied replies."""

    def __init__(
        self, train: Path, text: BufferedReader, positions: BufferedReader
    ) -> None:
        """Open the integer side of the original positional index."""
        self.counts = numbers(train / "counts")
        self.size = (train / "text").stat().st_size // 4
        self.text, self.position = reader(text), reader(positions)

    def key(self, index: int) -> tuple[int, int]:
        """Give the two preceding Masses, nearest first as in the index."""
        i = self.position(index)
        left = self.text(i - 1)
        return left, self.text(i - 2) if left else 0

    def bounds(self, words: Answer) -> tuple[int, int]:
        """Locate a pair or triple in the occurrences of its last Mass."""
        y, z = words[-2:]
        lo, hi = self.counts[z : z + 2]
        points = range(hi)
        first = (y, words[0]) if len(words) == 3 else (y, 0)
        last = (y, words[0] + 1) if len(words) == 3 else (y + 1, 0)
        a = bisect_left(points, first, lo, key=self.key)
        return a, bisect_left(points, last, a, key=self.key)

    def contains(self, words: Answer) -> bool:
        """Verify a whole placement around its least common adjacent triple."""
        if len(words) <= 3:
            lo, hi = self.bounds(words)
            return lo < hi
        best = (self.size, 0, 0)
        for i in range(len(words) - 2):
            lo, hi = self.bounds(words[i : i + 3])
            if lo == hi:
                return False
            best = min(best, (hi - lo, lo, i))
        n, lo, i = best
        for j in range(lo, lo + n):
            start = self.position(j) - 2 - i
            if (
                start >= 2
                and start + len(words) <= self.size
                and all(self.text(start + k) == w for k, w in enumerate(words))
            ):
                return True
        return False

    def largest(self, words: Answer) -> int:
        """Find the first missing length by direct checks of real positions."""
        if max(words) >= len(self.counts) - 1:
            return 0
        for k in range(2, 7):
            if any(not self.contains(words[j : j + k]) for j in range(7 - k)):
                return k - 1
        return 6


class Evidence:
    """Use a supplied witness when available and direct lookup otherwise."""

    def __init__(self, data: Records, work: Path, index: Pieces) -> None:
        """Keep the same one-site widths used in the author analysis."""
        self.data, self.work, self.index = data, work, index
        self.sites = iter(numbers(work / "positions"))
        directory = data.root / "prose"
        self.pages = numbers(directory / data.split / "pages")
        self.widths = numbers(directory / "literal" / (data.split + ".one"))[::8]
        self.first = [p - i - 2 for i, p in enumerate(data.starts)]

    def supplied(self, rid: int, reply: Answer, pos: int) -> tuple[str, int]:
        """Check that the cited occurrence was wholly visible at that cut."""
        i = bisect_right(self.data.starts, pos) - 1
        row = bisect_right(self.first, rid) - 1
        if (
            self.pages[i] != self.pages[row]
            or pos + 5 > rid + row + 2
            or tuple(self.data.text[pos : pos + 6]) != reply
        ):
            raise ValueError("Earlier occurrence not supplied")
        return ("earlier" if i < row else "opening"), extent(
            self.widths, pos - i - 2 + 6
        )

    def lengths(self, source: Ledger) -> Iterator[tuple[str, int]]:
        """Give the first source and largest shared piece length of each reply."""
        prior = iter(numbers(self.work / source.name / "earlier"))
        for rid, reply in replies(source.path):
            if not complete(reply):
                continue
            if next(self.sites):
                yield "training", 6
                continue
            if pos := next(prior):
                group, k = self.supplied(rid, reply, pos)
            else:
                group, k = "unsupplied", self.index.largest(reply)
            if k == 6 or (not k) != (max(reply) >= len(self.index.counts) - 1):
                raise ValueError("Collection width disagrees with training exposure")
            yield group, k
        if next(prior, None) is not None:
            raise ValueError("Unused local witnesses")


def report(data: Records, sources: list[Ledger], work: Path) -> None:
    """Show all observed widths, broken down by first available source."""
    print("writer source total", *range(7))
    with (
        (data.train / "text").open("rb") as text,
        (data.train / "positions").open("rb") as positions,
    ):
        evidence = Evidence(data, work, Pieces(data.train, text, positions))
        for source in sources:
            totals: dict[str, list[int]] = defaultdict(lambda: [0] * 7)
            for key, k in evidence.lengths(source):
                totals["all"][k] += 1
                totals[key][k] += 1
            for key, counts in sorted(totals.items()):
                print(source.name, key, sum(counts), *counts, flush=True)
        if next(evidence.sites, None) is not None:
            raise ValueError("Unused training witnesses")
