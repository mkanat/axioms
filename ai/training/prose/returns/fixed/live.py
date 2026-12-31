"""Independently check how a proposed return behaves after its three left neighbors."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.live.names import Words


class Counts(NamedTuple):
    """Distinct articles with L, LY, LY with no prior Y, LY with prior Y, and LX."""

    a: int
    y: int
    f: int
    p: int
    x: int

    def retain(self) -> bool:
        """Keep Y when most other pages agree and three demonstrate it standing alone."""
        return self.f >= 3 and 2 * self.y > self.a and self.y > self.x

    def summary(self) -> str:
        """Trace every part of the decision, even a failure to retain."""
        return (
            f"after last three in {self.a} other articles, donor in {self.y} "
            f"({self.f} without prior, {self.p} with prior), replacement in {self.x}"
        )


def table(path: Path) -> memoryview[int]:
    """Read position IDs in training order."""
    return memoryview(mapped(path)).cast("I")


class Check:
    """Use the ordinary position index only. No links to earlier occurrences are needed."""

    def __init__(self, base: Path) -> None:
        """Map only the training tables."""
        folder = base / "links" / "index"
        self.text = table(folder / "text")
        self.positions = table(folder / "positions")
        self.counts = table(folder / "counts")
        self.starts = table(folder / "starts")
        self.pages = table(base / "prose" / "train" / "pages")

    def endings(self, q: int) -> memoryview[int]:
        """Locate all sites of the three ordered Masses just before q."""
        a, b, c = self.text[q - 3 : q]
        begin, stop = self.counts[c : c + 2]
        for offset, value in enumerate((b, a), 1):

            def prior(p: int, j: int = offset) -> int:
                return self.text[p - j]

            begin = bisect_left(self.positions, value, begin, stop, key=prior)
            stop = bisect_right(self.positions, value, begin, stop, key=prior)
        return self.positions[begin:stop]

    def count(self, prefix: Words, ballot: list[int]) -> Counts:
        """Look for earlier complete Y by direct search, including multi-position Y."""
        p, start, y, _, _, w, v, h = ballot[:8]
        q = p + 1 + h
        old = self.text[y : y + v]
        new = prefix[start : start + w]
        if not v or not w or self.text[q : q + v] != old:
            raise ValueError("Invalid return site")
        return self.compare(q, old, new)

    def compare(self, q: int, old: memoryview[int], new: Words) -> Counts:
        """Count article membership, separately for each condition."""
        v, w = len(old), len(new)
        skip = self.pages[bisect_right(self.starts, q) - 1]
        articles: set[int] = set()
        donors: set[int] = set()
        first: set[int] = set()
        earlier: set[int] = set()
        changes: set[int] = set()
        for site in self.endings(q):
            row = bisect_right(self.starts, site) - 1
            article = self.pages[row]
            if article == skip:
                continue
            articles.add(article)
            k = site + 1
            if self.text[k : k + v] == old:
                donors.add(article)
                if any(
                    self.text[j : j + v] == old
                    for j in range(self.starts[row], k + 1 - v)
                ):
                    earlier.add(article)
                else:
                    first.add(article)
            if tuple(self.text[k : k + w]) == new:
                changes.add(article)
        return Counts(*(len(s) for s in (articles, donors, first, earlier, changes)))
