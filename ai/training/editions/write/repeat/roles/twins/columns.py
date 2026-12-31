"""Read several signed positions simultaneously around each aligned occurrence."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.roles.matrix import observations
from ai.training.editions.write.reverse.local import START
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.editions.write.run import Seq

type Offsets = dict[int, str]


def visible(a: Seq, b: Seq, i: int, j: int) -> Offsets:
    """Use negative positions in the rendering and positive ones in the source."""
    result = {}
    for n in range(1, WIDE + 1):
        if j - n == -1:
            result[-n] = START
        elif j >= n:
            result[-n] = b[j - n]
        if i + n < len(a):
            result[n] = a[i + n]
    return result


def at_least(matches: list[int]) -> list[int]:
    """Keep the set of sites agreeing in at least n of the requested columns."""
    seen = []
    for column in matches:
        seen.append(0)
        for i in range(len(seen) - 1, 0, -1):
            seen[i] |= seen[i - 1] & column
        seen[0] |= column
    return [m.bit_count() for m in seen]


def reverse_distance(d: int) -> int:
    """Reverse the order of the more distant columns on each side independently."""
    return (WIDE + 2 - abs(d)) * (1 if d > 0 else -1)


FULL = ("row", "column")
FAR = ("outside", "left", "right", "reverse", "reflect", "first", "last")
MERGED = {
    "joined": "outside",
    "joined_row": "row",
    "joined_left": "left",
    "joined_right": "right",
    "joined_reverse": "reverse",
    "joined_reflect": "reflect",
    "mismatch": "outside",
}
METHODS = (*FULL, *FAR, *MERGED)


@dataclass
class Locations:
    """Each bit is a separate site. A column can be a complete Mass or a letter."""

    n: int = 0
    words: dict[tuple[int, str], int] = field(default_factory=dict)
    first: dict[tuple[int, str], int] = field(default_factory=dict)
    last: dict[tuple[int, str], int] = field(default_factory=dict)

    def enter(self, entries: Offsets) -> None:
        """Preserve which positions occurred together in the same training observation."""
        mask = 1 << self.n
        for d, w in entries.items():
            for index, v in ((self.words, w), (self.first, w[0]), (self.last, w[-1])):
                index[(d, v)] = index.get((d, v), 0) | mask
        self.n += 1

    def votes(self, method: str, entries: Offsets) -> list[int]:
        """Return the number of witnesses for each level of simultaneous agreement."""
        columns = []
        for d, w in entries.items():
            if method in FAR and abs(d) == 1:
                continue
            if (method == "left" and d > 0) or (method == "right" and d < 0):
                continue
            key = (
                reverse_distance(d)
                if method == "reverse"
                else -d
                if method == "reflect"
                else d
            )
            if method == "first":
                c = self.first.get((key, w[0]), 0)
            elif method == "last":
                c = self.last.get((key, w[-1]), 0)
            else:
                c = self.words.get((key, w), 0)
            columns.append(c)
        if method == "column":
            return [sum(m.bit_count() >= 2 for m in columns)]
        return at_least(columns)


class Winner(NamedTuple):
    """The chosen spelling, number of positions and counts for each option."""

    word: str
    depth: int
    same: int
    other: int


type Family = dict[tuple[str, str], tuple[str, ...]]


class Table:
    """Read a set of candidate aligned positions by their first word pair."""

    def __init__(self, forms: set[tuple[str, str]]) -> None:
        """Limit storage to the pairs used by the current questions."""
        self.sites = {key: Locations() for key in forms}
        self.aligned: Family = {}
        self.opposed: Family = {}

    def enter(self, data: Iterable[str], cuts: Iterable[str]) -> None:
        """Read only corresponding interval starts in the training books."""
        for line, raw in zip(data, cuts, strict=True):
            lhs, rhs = line.split("\t")
            a, b = (*lhs.split(), END), (*rhs.split(), END)
            for (i, j), (u, v) in pairwise(observations(raw)):
                if u - i > WIDE or v - j > WIDE:
                    continue
                if site := self.sites.get((a[i], b[j])):
                    site.enter(visible(a, b, i, j))

    def align(
        self, pairs: list[tuple[str, str, str]]
    ) -> list[tuple[str, str, str, str, str, int, int]]:
        """Identify the more similar ordering of two pairs using immediate positions."""
        profiles = {
            key: {
                p
                for p, m in site.words.items()
                if abs(p[0]) == 1 and m.bit_count() >= 2
            }
            for key, site in self.sites.items()
        }
        evidence = []
        for x, y, z in pairs:
            a, b = profiles[(x, y)], profiles[(x, z)]
            near: list[str] = []
            far: list[str] = []
            for v, u, w in pairs:
                if v != x or y == u:
                    continue
                c, d = profiles[(x, u)], profiles[(x, w)]
                same = len(a & c) + len(b & d)
                swapped = len(a & d) + len(b & c)
                evidence.append((x, y, z, u, w, same, swapped))
                if same != swapped:
                    near.append(u if same > swapped else w)
                    far.append(w if same > swapped else u)
            self.aligned[(x, y)] = (y, *near)
            self.aligned[(x, z)] = (z, *far)
            self.opposed[(x, y)] = (y, *far)
            self.opposed[(x, z)] = (z, *near)
        return evidence

    def counts(self, method: str, x: str, y: str, entries: Offsets) -> list[int]:
        """Combine disjoint site counts across positions aligned by Mobility."""
        if method not in MERGED:
            return self.sites[(x, y)].votes(method, entries)
        forms = self.opposed if method == "mismatch" else self.aligned
        values = [
            self.sites[(x, w)].votes(MERGED[method], entries) for w in forms[(x, y)]
        ]
        return [sum(c) for c in zip(*values, strict=True)]

    def decide(
        self, method: str, x: str, forms: tuple[str, str], entries: Offsets
    ) -> Winner:
        """Back off on a tied or unsupported reading and otherwise retain the first form."""
        old, new = forms
        a = self.counts(method, x, old, entries)
        b = self.counts(method, x, new, entries)
        for depth in range(len(a), 0, -1):
            u, v = a[depth - 1], b[depth - 1]
            if max(u, v) >= 2 and u != v:
                return Winner(old if u > v else new, depth, u, v)
        return Winner(old, 0, 0, 0)
