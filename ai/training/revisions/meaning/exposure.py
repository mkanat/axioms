"""Check fixed comparisons at matched editorial and ordinary page exposures."""

from __future__ import annotations

from array import array
from bisect import bisect_left
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.evidence import SIZES
from ai.training.revisions.meaning.lookup import Pairs
from ai.training.revisions.meaning.positions import DISTINCT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Numbers


class Exposure:
    """Separate marginal edit opportunity from counts favoring one particular pair."""

    def __init__(self, folder: Path, role: str) -> None:
        """Count partners on both sides of every observed exchange."""
        self.direct = role == "arcs"
        self.ids = Pairs(folder, role).keys
        self.gaps = memoryview(mapped(folder / (role + ".positions"))).cast("I")[::9]
        self.pages = memoryview(mapped(folder / "ranges")).cast("I")[1::2]
        n = len(self.pages) - 1
        self.low = bytearray(n)
        self.counts: array[int] = array("I", [0]) * n
        strong: array[int] = array("I", [0]) * n
        fmt = SIZES["arcs"]
        with mapped(folder / "arcs") as data:
            for row in fmt.iter_unpack(data):
                x, y = int(row[0]), int(row[1])
                if row[13]:
                    self.low[x] = self.low[y] = 1
                if self.direct:
                    self.counts[x] += 1
                    self.counts[y] += 1
                elif row[3] >= 2:
                    strong[x] += 1
                    strong[y] += 1
            if not self.direct:
                for row in fmt.iter_unpack(data):
                    if row[3] >= 2:
                        x, y = int(row[0]), int(row[1])
                        self.counts[x] += 2 <= strong[y] <= 64
                        self.counts[y] += 2 <= strong[x] <= 64

    def removed(self, x: int, y: int) -> int:
        """Return the number of pages excluded for occurring in both samples."""
        key = (min(x, y) << 32) + max(x, y)
        i = bisect_left(self.ids, key)
        if self.ids[i] != key:
            raise ValueError("Pair order changed")
        return self.gaps[i]

    def degree(self, y: int) -> int:
        """Count different other partners, or possible intermediaries for an indirect link."""
        return self.counts[y] - int(self.direct)

    def slices(
        self, x: int, p: tuple[int, int, Numbers], q: tuple[int, int, Numbers]
    ) -> Iterator[str]:
        """Keep conditionally balanced comparisons, including ordinary and edit frequency."""
        a, fp, positive = p
        b, fq, negative = q
        lowercase = (
            (positive[12] > 0 and negative[12] > 0)
            if self.direct
            else all(self.low[i] for i in (x, a, b))
        )
        if lowercase:
            yield "lower"
            if fp & fq & DISTINCT:
                yield "lower_strict"
        low, high = sorted((self.degree(a), self.degree(b)))
        matched = low > 0 and high <= 2 * low
        if matched:
            yield "degree2"
            f, g = sorted((self.pages[a], self.pages[b]))
            if f > 0 and g <= 2 * f:
                yield "degree_freq2"
        if (
            min(self.pages[x], self.pages[a], self.pages[b]) >= 64
            and not self.removed(x, a)
            and not self.removed(x, b)
        ):
            yield "full_without_removal"
            if matched:
                yield "full_degree2"
