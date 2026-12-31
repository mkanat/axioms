"""Reapply observed split intervals as new origins across unpaired pages."""

from __future__ import annotations

from collections import defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import FLANK, SINGLE
from ai.training.simple.shapes.ballot import LIMIT, Site
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import (
    SIMPLE,
    WORK,
    bodies,
    double,
    pairs,
    singleton,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Rows, Words


class Address(NamedTuple):
    """A specific training use of one of the observed intervals."""

    page: int
    simple: bool
    row: int
    low: int
    high: int

    def site(self, text: Words, proposed: Words) -> Site:
        """Use only the observed flanks of this source text."""
        return Site(
            self.page,
            text[max(0, self.low - LIMIT) : self.low][::-1],
            text[self.high : self.high + LIMIT],
            text[self.low : self.high],
            proposed,
        )


class Post(NamedTuple):
    """A remembered position spanning a mark."""

    interval: Words
    where: Address


def key(body: Words, i: int, j: int) -> bytes:
    """Identify exactly two Masses on either side. Training tokens contain no tabs."""
    return "\t".join((body[i - 2], body[i - 1], body[j], body[j + 1])).encode()


def licensed(body: Words, i: int, j: int) -> bool:
    """Use the same two-flank spelling restriction as in the original observations."""
    return (body[i - 1].isalpha() or body[i - 2].isalpha()) and (
        body[j].isalpha() or body[j + 1].isalpha()
    )


def units(folder: Path, end: str, skip: set[int]) -> Iterator[tuple[int, bool, Rows]]:
    """Withhold *all* pages that provided any of the unambiguous training changes."""
    for page, a, b in pairs(folder, "train"):
        if page not in skip:
            yield page, False, bodies(a, end)
            yield page, True, bodies(b, end)


def remember(records: list[Post], hit: Post) -> None:
    """Two distinct pages suffice to find the first witness outside any given page."""
    used = 0
    for r in records:
        if r.interval == hit.interval:
            used += 1
            if r.where.page == hit.where.page or used == 2:
                return
    records.append(hit)


type Index = dict[bytes, list[Post]]
type Identity = tuple[bytes, Words, Words]
type Notices = dict[Identity, tuple[Address, Address]]


def separated(data: Material, folder: Path, skip: set[int]) -> Index:
    """Use the interval containing the mark as the origin."""
    known: dict[Words, Words] = {}
    for row in data.rows:
        a = row.alignment
        part = row.two[a.u : a.v]
        known[part] = part
    widths = sorted({(s.index(data.end), len(s) - s.index(data.end)) for s in known})
    out: Index = defaultdict(list)
    for page, simple, rows in units(folder, data.end, skip):
        for n, (a, b) in enumerate(pairwise(rows)):
            if not double(a, b):
                continue
            text = (*a, data.end, *b)
            m = len(a)
            for left, r in widths:
                i, j = m - left, m + r
                if i < FLANK or j + FLANK > len(text):
                    continue
                v = known.get(text[i:j])
                if v is not None and licensed(text, i, j):
                    places = out[key(text, i, j)]
                    remember(places, Post(v, Address(page, simple, n, i, j)))
    return out


class Search:
    """Search unpaired pages for matching positions of *both* earlier intervals."""

    def __init__(self, data: Material, folder: Path) -> None:
        """Reserve all direct source pages for the first observation."""
        self.folder = folder
        self.end = data.end
        self.old: set[Identity] = set()
        self.skip: set[int] = set()
        self.forms: dict[Words, set[Words]] = defaultdict(set)
        for example in data.rows:
            i, j, u, v, _, _ = example.alignment
            before = example.one[i:j]
            after = example.two[u:v]
            self.forms[before].add(after)
            self.old.add((key(example.one, i, j), before, after))
            self.skip.add(example.page)
        self.index = separated(data, folder, self.skip)
        self.added: Notices = {}
        self.repeated: set[Identity] = set()

    def consider(self, s: Address, text: Words) -> None:
        """Pair the first two uses on different pages and keep a single witness."""
        u = text[s.low : s.high]
        k = key(text, s.low, s.high)
        if k not in self.index:
            return
        for p in self.index[k]:
            if p.where.page == s.page or p.interval not in self.forms[u]:
                continue
            name = (k, u, p.interval)
            if name in self.old:
                self.repeated.add(name)
            else:
                self.added.setdefault(name, (s, p.where))

    def collect(self) -> Notices:
        """Inspect every eligible position of each original one-unit interval."""
        for page, simple, rows in units(self.folder, self.end, self.skip):
            for row, text in enumerate(rows):
                if not singleton(text):
                    continue
                for i in range(FLANK, len(text) - FLANK + 1):
                    for j in range(i, min(i + SINGLE, len(text) - FLANK) + 1):
                        if text[i:j] in self.forms:
                            self.consider(Address(page, simple, row, i, j), text)
        print(
            "Separate contexts",
            len(self.index),
            "original",
            len(self.old),
            "repeated",
            len(self.repeated),
            "added",
            len(self.added),
        )
        return self.added


def wanted(picked: Notices, end: str, folder: Path) -> dict[Address, Words]:
    """Recover the actual flanks on either side of the inferred exchange."""
    requests: dict[tuple[int, bool], set[tuple[Address, bool]]] = defaultdict(set)
    for s, t in picked.values():
        requests[(s.page, s.simple)].add((s, True))
        requests[(t.page, t.simple)].add((t, False))
    found: dict[Address, Words] = {}
    for page, simple, rows in units(folder, end, set()):
        for k, single in requests.get((page, simple), ()):
            text = rows[k.row]
            if not single:
                text = (*text, end, *rows[k.row + 1])
            found[k] = text
    return found


def describe(here: Sequence[str] | Sequence[int]) -> str:
    """Store a tuple as a single TSV cell."""
    return " ".join(map(str, here))


def write_rows(found: Notices, end: str, folder: Path, path: Path) -> None:
    """Publish the exact origins of every inferred exchange, in occurrence order."""
    text = wanted(found, end, folder)
    with path.open("w", encoding="utf-8") as out:
        for (frame, before, after), (left, right) in found.items():
            x, y = text[left], text[right]
            if (
                key(x, left.low, left.high) != frame
                or key(y, right.low, right.high) != frame
                or x[left.low : left.high] != before
                or y[right.low : right.high] != after
                or left.page == right.page
            ):
                raise ValueError("Unverified extension")
            a, b = left.site(x, after), right.site(y, before)
            print(
                *map(int, left),
                *map(int, right),
                describe(a.left),
                describe(a.right),
                describe(b.left),
                describe(b.right),
                describe(before),
                describe(after),
                sep="\t",
                file=out,
            )


def sites(path: Path, *, split: bool) -> Iterator[Site]:
    """Read unpaired placements in the requested direction."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            cells = line.removesuffix("\n").split("\t")
            left, r, u, v, s, t = (tuple(part.split()) for part in cells[10:])
            if split:
                yield Site(int(cells[0]), left, r, s, t)
            else:
                yield Site(int(cells[5]), u, v, t, s)


def learn(folder: Path = SIMPLE, work: Path = WORK) -> None:
    """Use two disjoint information sources to extend the observations."""
    data = load(work)
    found = Search(data, folder).collect()
    write_rows(found, data.end, folder, work / "extended.tsv")


if __name__ == "__main__":
    learn()
