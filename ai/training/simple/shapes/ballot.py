"""Vote for a joint placement and expression, keeping the supporting rows."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import AFTER, BEFORE, FLANK, SINGLE, Move

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.shapes.align import Observation
    from ai.training.simple.shapes.rows import Words

# One denotes the nearest neighbor. A wider match continues outwards.
LIMIT = 12
type Rank = tuple[int, ...]


class Site(NamedTuple):
    """A literal placement observed relative to its two ordered flanks."""

    page: int
    left: Words
    right: Words
    before: Words
    after: Words

    @classmethod
    def from_row(cls, row: Observation, *, split: bool) -> Site:
        """Read the outside evidence on the source side of the exchange."""
        where = row.alignment.exchange(row.one, row.two, split=split)
        source = row.one if split else row.two
        i, j, v = where
        return cls(
            row.page,
            source[max(0, i - LIMIT) : i][::-1],
            source[j : j + LIMIT],
            source[i:j],
            v,
        )


def shared(a: Words, b: Words) -> int:
    """Count equal positions proceeding outwards on one side of the interval."""
    for k, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return k
    return min(len(a), len(b))


def locations(text: Words, end: str, *, split: bool) -> Iterator[tuple[int, int]]:
    """Enumerate exactly the intervals allowed by the width and word requirements."""
    n = len(text)
    if split:
        cuts = (
            (i, j)
            for i in range(FLANK, n - FLANK + 1)
            for j in range(i, min(i + SINGLE, n - FLANK) + 1)
        )
    else:
        m = text.index(end)
        cuts = (
            (i, j)
            for i in range(max(FLANK, m - BEFORE), m + 1)
            for j in range(m + 1, min(m + AFTER + 1, n - FLANK) + 1)
        )
    for i, j in cuts:
        if (text[i - 1].isalpha() or text[i - 2].isalpha()) and (
            text[j].isalpha() or text[j + 1].isalpha()
        ):
            yield i, j


@dataclass(slots=True)
class Occupants:
    """Distinct pages using a given replacement of one observed interval."""

    pages: dict[Words, set[int]] = field(default_factory=lambda: defaultdict(set))
    left: dict[str, list[Site]] = field(default_factory=lambda: defaultdict(list))
    right: dict[str, list[Site]] = field(default_factory=lambda: defaultdict(list))

    selected: Words | None = None

    def add(self, site: Site) -> None:
        """Keep every occurrence. Keep page counts separately."""
        self.selected = None
        self.pages[site.after].add(site.page)
        self.left[site.left[0]].append(site)
        self.right[site.right[0]].append(site)

    def mode(self) -> Words:
        """Give each replacement one vote per article, breaking ties by first use."""
        if self.selected is None:
            self.selected = max(self.pages, key=lambda k: len(self.pages[k]))
        return self.selected

    def matches(self, left: Words, right: Words) -> Iterator[tuple[Site, int, int]]:
        """Keep all agreeing sites, counting a joint agreement exactly once."""
        for w in self.left.get(left[0], ()):
            yield w, shared(left, w.left), shared(right, w.right)
        for w in self.right.get(right[0], ()):
            if w.left[0] != left[0]:
                yield w, 0, shared(right, w.right)


@dataclass(slots=True)
class Tally:
    """Evidence for one new interval in one position on the supplied text."""

    total: int
    left: int = 0
    right: int = 0
    best: Rank = ()
    support: set[int] = field(default_factory=set)
    both: set[int] = field(default_factory=set)
    before: set[int] = field(default_factory=set)
    after: set[int] = field(default_factory=set)
    left_top: set[int] = field(default_factory=set)
    right_top: set[int] = field(default_factory=set)

    def add(self, page: int, a: int, b: int) -> None:
        """Give each page at most one vote for each of the positions it attests."""
        if a and b:
            self.both.add(page)
        if a:
            self.before.add(page)
            if a > self.left:
                self.left = a
                self.left_top.clear()
            if a == self.left:
                self.left_top.add(page)
        if b:
            self.after.add(page)
            if b > self.right:
                self.right = b
                self.right_top.clear()
            if b == self.right:
                self.right_top.add(page)
        local = (int(bool(a and b)), a + b, min(a, b))
        if local > self.best:
            self.best = local
            self.support.clear()
        if local == self.best:
            self.support.add(page)

    def joint(self, k: int) -> Rank:
        """Ask for actual placements of both flanks before extending the agreement."""
        together, span, shorter = self.best
        return together, k + span, shorter, len(self.support), self.total

    def across(self, k: int) -> Rank:
        """Allow a left observation and a right observation from different sites."""
        a, b = self.left, self.right
        return (
            int(bool(a and b)),
            k + a + b,
            min(a, b),
            min(len(self.left_top), len(self.right_top)),
            self.total,
        )

    def neighbors(self, k: int) -> Rank:
        """Allow at most one matching position on either side."""
        if self.both:
            return 1, k + 2, len(self.both), self.total
        return 0, k + 1, len(self.before | self.after), self.total

    def prior(self, k: int) -> Rank:
        """Rank choices using only left observations."""
        return int(self.left > 0), k + self.left, len(self.left_top), self.total

    def later(self, k: int) -> Rank:
        """Rank choices using only right observations."""
        return int(self.right > 0), k + self.right, len(self.right_top), self.total


@dataclass(slots=True)
class Candidates:
    """Store the choices for one supply of words."""

    votes: dict[Move, Tally] = field(default_factory=dict)
    common: dict[Move, int] = field(default_factory=dict)

    def ordered(self, method: str = "joint") -> list[Move]:
        """Rank placements by observed support. Use position and spelling to settle ties."""

        def score(item: Move) -> Rank:
            c = self.votes[item]
            k = item.width()
            if method == "joint":
                return c.joint(k)
            if method == "across":
                return c.across(k)
            if method == "neighbors":
                return c.neighbors(k)
            if method == "prior":
                return c.prior(k)
            if method == "later":
                return c.later(k)
            raise ValueError(f"Unknown decision {method}")

        # Left or right evidence unavailable for that control is excluded.
        return sorted(
            sorted(
                m
                for m, c in self.votes.items()
                if (method != "prior" or c.left) and (method != "later" or c.right)
            ),
            key=score,
            reverse=True,
        )

    def frequent(self, n: int) -> Move | None:
        """Choose a recurrent interval, then use distance from the middle for ties."""
        if not self.common:
            return None
        return max(
            self.common,
            key=lambda m: (self.common[m], m.width(), -abs(m.first + m.stop - n)),
        )

    def longest(self, n: int) -> Move | None:
        """Prefer the longest known interval, ignoring outer support."""
        if not self.common:
            return None
        return max(
            self.common,
            key=lambda m: (m.width(), self.common[m], -abs(m.first + m.stop - n)),
        )

    def record(
        self, i: int, j: int, bucket: Occupants, groups: Iterator[tuple[Site, int, int]]
    ) -> None:
        """Take one vote each for matching pairs of immediate flanks."""
        choice = bucket.mode()
        self.common[Move(i, j, choice)] = len(bucket.pages[choice])
        for w, a, b in groups:
            key = Move(i, j, w.after)
            if key not in self.votes:
                self.votes[key] = Tally(len(bucket.pages[w.after]))
            self.votes[key].add(w.page, a, b)


class Bank:
    """Look up uses of a Mass or Collection and the other occupants of its position."""

    def __init__(self, rows: Iterable[Site], end: str, *, split: bool) -> None:
        """Store the source position and proposed interval from each witnessed change."""
        self.end = end
        self.split = split
        self.buckets: dict[Words, Occupants] = defaultdict(Occupants)
        for site in rows:
            if site.before.count(end) != int(not split) or site.after.count(end) != int(
                split
            ):
                raise ValueError("Wrong boundary direction")
            self.buckets[site.before].add(site)

    def compare(self, text: Words, *, mirror: bool = False) -> Candidates:
        """Give each position in the input a turn as origin."""
        choices = Candidates()
        for i, j in locations(text, self.end, split=self.split):
            old = text[i:j]
            if old not in self.buckets:
                continue
            bucket = self.buckets[old]
            left = text[max(0, i - LIMIT) : i][::-1]
            right = text[j : j + LIMIT]
            if mirror:
                left, right = right, left
            choices.record(i, j, bucket, bucket.matches(left, right))
        return choices

    def fallback(self, text: Words, proposal: Move) -> Move:
        """Keep the proposed position and ignore the flanks when filling it."""
        i, j, _ = proposal
        return Move(i, j, self.buckets[text[i:j]].mode())

    def pick(self, text: Words) -> Move | None:
        """Return the writer's best observed placement or its longest fallback."""
        choices = self.compare(text)
        ordered = choices.ordered()
        return ordered[0] if ordered else choices.longest(len(text))
