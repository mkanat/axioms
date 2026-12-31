"""Test a change of signed paragraph positions at repeated exterior Masses."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.documents.project import cells, group, sites

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.movement.documents.project import Cells, Placement

# Columns 0..3 describe X, 4..7 describe Y, 8 is the empty position.
EMPTY = 8
WITNESSES = (
    *((i, EMPTY) for i in range(9)),
    *((i, j) for i in range(4) for j in range(4, 8) if i // 2 == (j - 4) // 2),
)


def conditions(mask: int) -> tuple[int, ...]:
    """Use no geometry, source adjacency, matched page ends or all three flags."""
    return 0, 1 + (mask & 1), 4 + (mask >> 1), 8 + mask


class Anchor(NamedTuple):
    """Keep one literal end, two literal ends, or just their location on the page."""

    first: int
    other: int
    a: str
    b: str
    flag: int

    @property
    def width(self) -> int:
        """Count constrained lexical positions on either side."""
        return sum(
            (1 if i % 4 < 2 else 2) for i in (self.first, self.other) if i != EMPTY
        )

    def fits(self, place: Placement) -> bool:
        """Independently verify all words and positional claims."""
        q = place.columns
        return (
            self.flag in conditions(place.mask)
            and q[self.first] == self.a
            and q[self.other] == self.b
        )


def options(texts: Iterable[str]) -> Iterator[Anchor]:
    """Induce possible origins from training movements."""
    for line in texts:
        _, mask, x, t, y, u = line.rstrip("\n").split("\t")
        q = (*cells(x, t), *cells(y, u), "")
        for i, j in WITNESSES:
            for c in conditions(int(mask)):
                yield Anchor(i, j, q[i], q[j], c)


def support(source: Path) -> list[tuple[Anchor, int, int]]:
    """Require observations on three or more different pages."""
    counts: Counter[Anchor] = Counter()
    by_site: Counter[Anchor] = Counter()
    with source.open(encoding="utf-8") as f:
        for _, examples in groupby(f, key=lambda s: s.partition("\t")[0]):
            present = Counter(options(examples))
            counts.update(present.keys())
            by_site.update(present)
    return sorted((a, n, by_site[a]) for a, n in counts.items() if n >= 3)


class Evidence(NamedTuple):
    """Reversals and exposures count pages and sites separately."""

    anchor: Anchor
    turns: int
    exposed: int
    occurrences: int
    positions: int

    def rank(
        self, *, raw: bool = False, local: bool = False
    ) -> tuple[Fraction, int, int, int]:
        """Use the same exposure comparison as for exchanges inside a paragraph."""
        rate = (
            Fraction(self.occurrences, self.positions)
            if local
            else Fraction(self.turns, self.exposed)
        )
        return (
            Fraction(self.turns) if raw else rate,
            self.turns if not raw else -self.exposed,
            self.anchor.width,
            sum(self.anchor.flag >= k for k in (1, 4, 8)),
        )

    def serialize(self) -> str:
        """Leave blanks for unused words."""
        return "\t".join(map(str, (*self.anchor, *self[1:])))

    @classmethod
    def read(cls, line: str) -> Evidence:
        """Parse a frozen training rule."""
        i, j, a, b, c, n, d, x, y = line.rstrip("\n").split("\t")
        return cls(Anchor(int(i), int(j), a, b, int(c)), int(n), int(d), int(x), int(y))


type ByWord = dict[str, dict[int, dict[str, list[list[int]]]]]


class Index:
    """Project onto the first exact spelling, then verify the optional second one."""

    def __init__(self, anchors: Iterable[Anchor]) -> None:
        """Represent each possible geometric arrangement separately."""
        self.at: list[ByWord] = [{} for _ in range(9)]
        for i, a in enumerate(anchors):
            first = self.at[a.first].setdefault(a.a, {})
            second = first.setdefault(a.other, {})
            rows = second.setdefault(a.b, [[] for _ in range(8)])
            for mask, row in enumerate(rows):
                if a.flag in conditions(mask):
                    row.append(i)

    def matches(self, q: Cells, mask: int) -> Iterator[int]:
        """Find each satisfied rule once."""
        for i, col in enumerate(self.at):
            if opts := col.get(q[i]):
                for j, which in opts.items():
                    if bymask := which.get(q[j]):
                        yield from bymask[mask]


def catalog(source: Path, moves: Path, output: Path) -> None:
    """Count every old opportunity, even on pages that retained their entire order."""
    kept = support(moves)
    print(len(kept), "repeated paragraph anchors", flush=True)
    index = Index(a for a, _, _ in kept)
    exposure = [0] * len(kept)
    opportunities = [0] * len(kept)
    n = 0
    with source.open(encoding="utf-8") as f:
        for _, rows in group(f):
            if len(rows) < 2:
                continue
            seen: set[int] = set()
            for p in sites(rows):
                for k in index.matches(p.columns, p.mask):
                    opportunities[k] += 1
                    seen.add(k)
                n += 1
            for k in seen:
                exposure[k] += 1
    print(n, "opportunities", flush=True)
    with output.open("w", encoding="utf-8") as f:
        for (a, x, m), y, s in zip(kept, exposure, opportunities, strict=True):
            if x > y or m > s or s < y:
                raise ValueError("More movements than source pages")
            print(Evidence(a, x, y, m, s).serialize(), file=f)
