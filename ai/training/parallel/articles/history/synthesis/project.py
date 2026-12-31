"""Combine a repeated Collection with a second earlier paragraph's ending."""

from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.origins import END, HISTORY, LIMIT, MAX_PREFIX

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row

WINDOW = 64
CONTEXT = 4
START = "<paragraph-start>"
type Occurrences = list[tuple[int, int]]


def vocabulary(row: Row) -> set[str]:
    """Ignore case and nonalphabetic tokens in the check for distinct origins."""
    return {x.casefold() for x in row if x.casefold().isalpha()}


def backwards(row: Row, i: int) -> Row:
    """Put the closest earlier symbol first and include Start."""
    return (*reversed(row[:i]), START)


def match(a: Row, b: Row) -> int:
    """Count consecutive agreements from an origin."""
    n = 0
    for x, y in zip(a, b, strict=False):
        if x != y:
            break
        n += 1
    return n


def after(row: Row, i: int) -> Row:
    """Return the next positions, including at most one End."""
    return (*row[i : i + LIMIT], END)[:LIMIT]


class Collection(NamedTuple):
    """Group all earlier occurrences with their observed extents."""

    sites: Occurrences
    widths: tuple[int, ...]


class Join(NamedTuple):
    """Record the three locations, two interval widths and supporting geometry."""

    a: int
    x: int
    r: int
    z: int
    s: int
    y: int
    u: int
    v: int
    prefix: int
    left: int
    right: int
    stop: int

    def strong(self) -> bool:
        """Require three earlier matches and a common following Mass."""
        return self.prefix >= 3 and self.right > 0

    def rank(self) -> tuple[int, ...]:
        """Prefer longer matches, similar widths and more recent witnesses."""
        return (
            self.prefix,
            self.left + self.right,
            -abs(self.u - self.v),
            self.a,
            self.r,
            self.s,
            -self.x,
            -self.z,
            -self.y,
            -self.u,
            -self.v,
        )


class History:
    """Index previous paragraphs once, keeping global paragraph numbers."""

    def __init__(self) -> None:
        """Start a fresh history for each page."""
        self.text: dict[int, Row] = {}
        self.letters: dict[int, set[str]] = {}
        self.at: dict[str, Occurrences] = defaultdict(list)
        self.pairs: dict[Row, Occurrences] = defaultdict(list)

    def add(self, n: int, row: Row) -> None:
        """Admit a paragraph after all of its openings have been processed."""
        if START in row or END in row:
            raise ValueError("Boundary collision")
        self.text[n] = row
        self.letters[n] = vocabulary(row)
        for i, x in enumerate(row):
            if x.isalpha():
                self.at[x].append((n, i))
                if 3 <= i < MAX_PREFIX:
                    self.pairs[row[i - 2 : i]].append((n, i))

    def sites(self, n: int, x: str) -> Occurrences:
        """Return every exact occurrence in the last 64 paragraphs."""
        entries = self.at.get(x, [])
        return entries[bisect_left(entries, (n - WINDOW, 0)) :]

    def widths(self, sites: Occurrences) -> tuple[int, ...]:
        """Take extensions seen at every origin, with alphabetic first and last."""
        n, j = sites[-1]
        common = self.text[n][j + 1 : j + LIMIT]
        if not common or not common[0].isalpha() or not common[0].casefold().isalpha():
            return ()
        for m, i in sites[:-1]:
            other = self.text[m][i + 1 : i + 1 + len(common)]
            common = common[: match(common, other)]
            if not common:
                return ()
        return tuple(i + 1 for i, w in enumerate(common) if w.isalpha())

    def excluded(self, n: int, start: Row, word: str) -> set[str]:
        """Collect words in the prefix or sharing any prior paragraph with word."""
        banned = vocabulary(start)
        for j in range(n - WINDOW, n):
            row = self.letters.get(j)
            if row is not None and word in row:
                banned.update(row)
        return banned

    def joins(self, n: int, start: Row) -> Iterator[Join]:
        """Find two sources whose lexical contributions must be separate."""
        y = start[-1]
        if not y.isalpha() or y in start[:-1]:
            return
        pair = start[-3:-1]
        matches = self.pairs.get(pair, [])
        outer = matches[bisect_left(matches, (n - HISTORY, 0)) :]
        if not outer:
            return
        yi = self.sites(n, y)
        if not yi or any(k >= 2 and self.text[j][k - 2 : k] == pair for j, k in yi):
            return
        vset = self.widths(yi)
        if not vset:
            return
        first = self.text[yi[0][0]][yi[0][1] + 1].casefold()
        if first in vocabulary(start):
            return
        excluded = self.excluded(n, start, first)
        for a, x in outer:
            old = self.text[a][x]
            if (
                first in self.letters[a]
                or old in start
                or old.casefold() == y.casefold()
            ):
                continue
            xi = self.sites(n, old)
            if not any(r != a for r, _ in xi):
                continue
            length = match(backwards(self.text[a], x), backwards(start, len(start) - 1))
            yield from self.combine((a, x, length), xi, Collection(yi, vset), excluded)

    def combine(
        self,
        anchor: tuple[int, int, int],
        old_sites: Occurrences,
        new: Collection,
        excluded: set[str],
    ) -> Iterator[Join]:
        """Align a second occurrence of the old interval with the proposed one."""
        a, x, length = anchor
        for u in self.widths(old_sites):
            tail = after(self.text[a], x + 1 + u)
            extra = next(
                (
                    p
                    for p, t in enumerate(tail, 1)
                    if t.casefold().isalpha() and t.casefold() not in excluded
                ),
                LIMIT,
            )
            if extra >= LIMIT:
                continue
            for r, z in old_sites:
                boundary = after(self.text[r], z + 1 + u)
                if r == a or tail[0] == boundary[0]:
                    continue
                for s, ypos in new.sites:
                    left = min(
                        CONTEXT,
                        match(
                            backwards(self.text[r], z),
                            backwards(self.text[s], ypos),
                        ),
                    )
                    for v in new.widths:
                        if v + extra > LIMIT:
                            continue
                        right = min(
                            CONTEXT,
                            match(boundary, after(self.text[s], ypos + 1 + v)),
                        )
                        yield Join(
                            a,
                            x,
                            r,
                            z,
                            s,
                            ypos,
                            u,
                            v,
                            length,
                            left,
                            right,
                            v + extra,
                        )
