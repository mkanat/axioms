"""Elect marked continuations in physical order using negative relative positions."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple, Protocol

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.gap.check.replay import Site, Words

RECORD = Struct("<23I")
MODES = ("column", "whole")


class Archive(Protocol):
    """Minimal physical access to raw or indexed training paragraphs."""

    @property
    def text(self) -> Sequence[int]:
        """Give the physical paragraph text, including zero boundaries."""
        ...

    def hits(self, key: Words) -> Sequence[int]:
        """Return all ending positions of a short contiguous sequence."""
        ...

    def page(self, address: int) -> int:
        """Identify the article containing this training position."""
        ...

    def reply(self, p: int) -> Words:
        """Read up to six positions after this one, padding at End."""
        ...


class Record(NamedTuple):
    """One offered replacement, including evidence and original controls."""

    request: int
    length: int
    n: int
    site: int
    d: int
    mask: int
    x: int
    y: int
    earlier: int
    other: int
    frequency: int
    alternative: int
    votes: int
    tied: int
    place: int
    varied: int
    exact: int
    exact_varied: int
    raw: int
    raw_d: int
    raw_mask: int
    raw_x: int
    raw_y: int

    def response(self, source: Archive) -> Words:
        """Rephrase all observed returns using the visible Mass."""
        return tuple(self.x if w == self.y else w for w in source.reply(self.site))


class Donor(NamedTuple):
    """An actual training occurrence before and after relabeling."""

    p: int
    d: int
    page: int
    y: int
    raw: Words
    marked: Words
    mask: int


def read_donor(source: Archive, site: Site) -> Donor:
    """Represent each return of Y as minus the address d of X."""
    p, d = site.p, site.distance
    y = source.text[p + 1 - d]
    raw = source.reply(p)
    marked = tuple(-d if w == y else w for w in raw)
    mask = sum(1 << j for j, w in enumerate(marked) if w < 0)
    return Donor(p, d, source.page(p), y, raw, marked, mask)


class Winner(NamedTuple):
    """Chosen site, number of leading votes and whether the count tied."""

    donor: Donor
    votes: int
    tied: int


def vote(group: list[Donor], *, marked: bool, whole: bool) -> Winner:
    """Resolve each tie using the first physical occurrence still participating."""
    rows = [(s, s.marked if marked else s.raw) for s in sorted(group)]
    count = tied = 0
    for j in range(6):
        keys = [w if whole else (w[j],) for _, w in rows]
        totals = Counter(keys)
        high = max(totals.values())
        key = next(k for k in keys if totals[k] == high)
        if j == 0:
            count = high
            tied = int(sum(n == high for n in totals.values()) > 1)
        rows = [row for row, k in zip(rows, keys, strict=True) if k == key]
        if whole or key == (0,) or len(rows) == 1:
            break
    return Winner(rows[0][0], count, tied)


def support(group: list[Donor]) -> tuple[int, int]:
    """Check actual pairs of donors for simultaneous article and Y differences."""
    flags = int(len({s.page for s in group}) >= 2) + 2 * int(
        len({s.y for s in group}) >= 2
    )
    pair = any(a.page != b.page and a.y != b.y for a, b in combinations(group, 2))
    if pair != (flags == 3):
        raise ValueError("Page and spelling tests disagree")
    return len(group), flags


def alternatives(source: Archive, q: Words, x: int) -> tuple[int, int, int]:
    """Return nearest distinct visible Mass and the two training frequencies."""
    n = len(source.hits((x,)))
    choices = [
        (abs(n - len(source.hits((z,)))), d, z)
        for d, z in enumerate(reversed(q), 1)
        if z != x
    ]
    if not choices:
        return 0, n, 0
    other = min(choices)[2]
    return other, n, len(source.hits((other,)))


def propose(
    source: Archive, i: int, q: Words, sites: list[Site]
) -> tuple[Record | None, Record | None]:
    """Use every maximal placement preserving the final visible position."""
    eligible = [s for s in sites if s.distance >= 2]
    length = max((s.length for s in eligible), default=0)
    group = [read_donor(source, s) for s in eligible if s.length == length]
    if not any(s.mask for s in group):
        return None, None

    def make(*, whole: bool) -> Record | None:
        winner = vote(group, marked=True, whole=whole)
        a = winner.donor
        if a.mask == 0 or (not whole and a.marked[0] >= 0):
            return None
        x = q[-a.d]
        if x == a.y or not 1 < a.d < length:
            raise ValueError(f"Invalid differing position at {i}")
        place = [s for s in group if s.d == a.d and s.mask == a.mask]
        exact = [s for s in group if s.marked == a.marked]
        raw = vote(group, marked=False, whole=whole).donor
        other, frequency, alternative = alternatives(source, q, x)
        n_place, evidence = support(place)
        n_exact, matched = support(exact)
        return Record(
            i,
            length,
            len(group),
            a.p,
            a.d,
            a.mask,
            x,
            a.y,
            q[-a.d - 1],
            other,
            frequency,
            alternative,
            winner.votes,
            winner.tied,
            n_place,
            evidence,
            n_exact,
            matched,
            raw.p,
            raw.d,
            raw.mask,
            q[-raw.d],
            raw.y,
        )

    return make(whole=False), make(whole=True)
