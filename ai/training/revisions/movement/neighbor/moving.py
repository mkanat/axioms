"""Find a recurring neighboring change, then look for that order in older passages."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import Pieces, observations
from ai.training.revisions.movement.frames import END, START, shape
from ai.training.revisions.movement.write import bounded, count, surface

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.movement.data import Observation, Words


class Source(NamedTuple):
    """One occurrence of A X Y, and the left neighbor found before Y X."""

    page: int
    x: Words
    y: Words
    left: Words
    right: Words
    a: str
    b: str

    @classmethod
    def from_event(cls, e: Observation) -> Source | None:
        """Observe a change of one preceding Mass, or movement with that Mass held."""
        p = e.parts
        if p.m or p.v or p.n or p.q:
            return None
        if len(p.u) == len(p.p) == 1:
            a, b = p.u[0], p.p[0]
            left = e.left
        elif not p.u and not p.p and e.left:
            a = b = e.left[-1]
            left = e.left[:-1]
        else:
            return None
        return cls(e.ref.page, p.x, p.y, (START, *left)[-2:], (*e.right, END)[:2], a, b)


class Task(NamedTuple):
    """The first and second competing Masses and the displaced Collections to query."""

    label: tuple[str, str]
    origins: frozenset[str]
    active: frozenset[Words]


def task(records: Iterable[Source]) -> Task:
    """Find the change occurring on the most pages. Give no words in advance."""
    sites = list(records)
    pages: defaultdict[tuple[str, str], set[int]] = defaultdict(set)
    for s in sites:
        if s.a != s.b:
            pages[(s.a, s.b)].add(s.page)
    label = max(pages, key=lambda k: len(pages[k]))
    leading: defaultdict[str, set[int]] = defaultdict(set)
    breadth: defaultdict[Words, set[int]] = defaultdict(set)
    for s in sites:
        if (s.a, s.b) == label and s.x[0] not in label:
            leading[s.x[0]].add(s.page)
        if s.a == label[0] and s.b in label:
            breadth[s.x].add(s.page)
    origins = frozenset(sorted(leading, key=lambda w: -len(leading[w]))[:3])
    active = frozenset(
        x for x, ids in breadth.items() if x[0] in origins and len(ids) >= 3
    )
    if not active:
        raise ValueError("No recurring displaced Collection")
    return Task(label, origins, active)


class Shift(NamedTuple):
    """The proposed movement and two predictions from other movements."""

    at: int
    x: Words
    y: Words
    prior: int
    exact: int
    votes: int
    total: int
    same: int
    seen_y: bool

    def parts(self, label: tuple[str, str], option: int) -> Pieces:
        """Move the actual X and Y from the prompt."""
        return Pieces((label[0],), self.x, (), self.y, (), (label[option],), (), ())

    def key(self, sites: list[Source], row: Words) -> tuple[int, ...]:
        """Prefer the longest known X, exact Y, then shared exterior positions."""
        before = (START, *row[max(0, self.at - 2) : self.at])[-2:]
        end = self.at + 1 + len(self.x) + len(self.y)
        after = (*row[end : end + 2], END)[:2]

        def reach(a: Words, b: Words) -> int:
            for i in range(min(len(a), len(b))):
                if a[i] != b[i]:
                    return i
            return min(len(a), len(b))

        widths = Counter(
            reach(s.left[::-1], before[::-1]) + reach(s.right, after) for s in sites
        )
        best = max(widths)
        return (
            len(self.x),
            int(bool(self.same)),
            best,
            widths[best],
            self.total,
            -len(self.y),
        )


def form(words: Words) -> Words:
    """Vary the letters of each Collection while holding its positions."""
    return tuple(map(shape, words))


class Changes:
    """Use learned changes of a preceding Mass without release dates or a dictionary."""

    def __init__(self, events: Path) -> None:
        """Retain page identities only for counting and withholding moving pages."""
        self.excluded: set[int] = set()
        sources = []
        with events.open(encoding="utf-8") as f:
            for e in observations(f):
                self.excluded.add(e.ref.page)
                if s := Source.from_event(e):
                    sources.append(s)
        self.task = task(sources)
        self.label = self.task.label
        self.y_seen: set[Words] = set()
        self.pattern: defaultdict[tuple[Words, Words], list[Source]] = defaultdict(list)
        for s in sources:
            if s.a == self.label[0] and s.b in self.label:
                self.y_seen.add(s.y)
                if s.x in self.task.active:
                    self.pattern[(s.x, form(s.y))].append(s)

    def options(self, row: Words, at: int) -> Iterator[Shift]:
        """Generate alternatives solely at the learned old position."""
        text = surface((START, *row, END))
        for (x, template), sites in self.pattern.items():
            ystart = at + 1 + len(x)
            if row[at + 1 : ystart] != x:
                continue
            y = row[ystart : ystart + len(template)]
            if form(y) != template or y[0] == x[0]:
                continue
            same = [s for s in sites if s.y == y]
            if not same and len({s.y for s in sites}) < 2:
                continue
            votes = sum(s.b == self.label[1] for s in sites)
            prior = int(2 * votes > len(sites))
            exact = sum(s.b == self.label[1] for s in same)
            direct = prior if 2 * exact == len(same) else int(2 * exact > len(same))
            shift = Shift(
                at, x, y, prior, direct, votes, len(sites), len(same), y in self.y_seen
            )
            p = shift.parts(self.label, 0)
            if count(text, bounded(row, at, p, p.old)) != 1:
                continue
            if any(
                count(text, bounded(row, at, p, shift.parts(self.label, k).new))
                for k in (0, 1)
            ):
                continue
            yield shift

    def ask(self, row: Words) -> Iterator[Shift]:
        """Make at most one choice of X and Y for each eligible old anchor."""
        for at, w in enumerate(row):
            if (
                w != self.label[0]
                or at + 2 >= len(row)
                or row[at + 1] not in self.task.origins
            ):
                continue
            found = list(self.options(row, at))
            if found:
                yield max(
                    found, key=lambda d: d.key(self.pattern[(d.x, form(d.y))], row)
                )
