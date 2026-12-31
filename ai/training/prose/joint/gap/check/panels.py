"""Independent pilot controls, author observations and paired article counts."""

from __future__ import annotations

import csv
from array import array
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from .replay import EMPTY, PILOT, Site, Training, decide, read

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from .replay import Decision, Words

type Key = tuple[int, str, str]
type Groups = dict[Key, Panel]


class Event(NamedTuple):
    """One opening on which a pair of replies can be compared."""

    page: int
    before: bool
    after: bool
    changed: bool


class Opening(NamedTuple):
    """Scoring inputs, including the author's words and exposure screens."""

    i: int
    page: int
    q: Words
    truth: Words
    one: Decision
    three: Decision
    clear: bool
    fresh: bool
    joined: bool

    def compare(self, h: int, old: Words, new: Words) -> Event:
        """Score +1 including immediate End or all six positions."""
        expected = self.truth[:h]
        a, b = old[:h], new[:h]
        return Event(self.page, a == expected, b == expected, a != b)


@dataclass
class Panel:
    """Paired results for a subset of openings."""

    n: int = 0
    changed: int = 0
    before: int = 0
    after: int = 0
    gain: int = 0
    loss: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, event: Event) -> None:
        """Preserve tied pages and their zeros when counting distinct pages."""
        self.n += 1
        self.changed += event.changed
        self.before += event.before
        self.after += event.after
        self.gain += event.after and not event.before
        self.loss += event.before and not event.after
        self.pages[event.page] += int(event.after) - int(event.before)

    def values(self, population: Panel) -> list[int]:
        """Produce all group and fallback counts, including extrema against zero."""
        values = [0, *self.pages.values()]
        return [
            self.n,
            len(self.pages),
            self.changed,
            self.before,
            self.after,
            self.gain,
            self.loss,
            sum(d > 0 for d in values),
            sum(d < 0 for d in values),
            max(values),
            min(values),
            population.n,
            population.before,
            population.before + self.gain - self.loss,
        ]


def verify(path: Path, groups: Groups, populations: Groups) -> None:
    """Require exactly the expected comparisons with every integer equal."""
    checked = set()
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        header = next(rows)
        columns = "horizon group method n pages changed before after gain loss up down largest smallest all_n all_before all_after"
        if header != columns.split():
            raise ValueError("Unexpected panel columns")
        for horizon, group, name, *raw in rows:
            key = (int(horizon), group, name)
            if key in checked or key not in groups:
                raise ValueError(f"Extra or duplicated group {key}")
            checked.add(key)
            panel = groups[key]
            expected = panel.values(populations.get(key, panel))
            if list(map(int, raw)) != expected:
                raise ValueError(
                    f"Different counts for {key}. Expected {expected}, got {raw}"
                )
    if checked != groups.keys():
        raise ValueError(f"Missing groups {set(groups) - checked}")
    print(len(checked), "verified groups")


def page_ids(path: Path) -> list[int]:
    """Recover the article ID of each paragraph directly from the source."""
    return [int(s) for s in path.read_text(encoding="ascii").splitlines()]


class Pilot(Training):
    """Recompute the two literal controls without reading prediction tables."""

    def __init__(self, source: Path = PILOT / "links") -> None:
        """Rebuild the raw case-folded paragraphs and article identifiers."""
        rows = list(read(source / "train.txt"))
        super().__init__(rows)
        self.articles = array("I", [0, 0])
        for row, page in zip(rows, page_ids(source / "train.ids"), strict=True):
            self.articles.extend([page] * (len(row) + 1))
        self.dev = [
            (page, self.encode(row))
            for row, page in zip(
                read(source / "dev.txt"), page_ids(source / "dev.ids"), strict=True
            )
        ]
        self.letters = {i for w, i in self.ids.items() if w.isalpha()}
        self.cache: dict[Words, tuple[Decision, Decision]] = {(): (EMPTY, EMPTY)}

    def hits(self, key: Words) -> Sequence[int]:
        """Look up a short, intact training sequence."""
        return self.index.get(key, [])

    def page(self, address: int) -> int:
        """Identify a training article by physical address."""
        return self.articles[address]

    def intervals(self, words: Words) -> Iterator[int]:
        """Enumerate exact interval endings through the rarest contained triple."""
        width = min(3, len(words))
        stop = min(
            range(width, len(words) + 1),
            key=lambda k: len(self.hits(words[k - width : k])),
        )
        for p in self.hits(words[stop - width : stop]):
            start = p + 1 - stop
            if start >= 2 and self.text[start : start + len(words)] == words:
                yield start + len(words) - 1

    def present(self, words: Words) -> bool:
        """Check for at least one matching placement inside a training paragraph."""
        return next(self.intervals(words), None) is not None

    def controls(self, q: Words) -> tuple[Decision, Decision]:
        """Check every shorter suffix until three distinct articles support it."""
        w = self.width(q)
        key = q[-w:] if w else ()
        current = key
        uncached = []
        while current not in self.cache:
            sites = [Site(p, len(current), 0) for p in self.intervals(current)]
            winner = decide(self, sites)
            if len({self.page(s.p) for s in sites}) >= 3:
                self.cache[current] = (winner, winner)
                break
            uncached.append((current, winner))
            current = current[1:]
        three = self.cache[current][1]
        for suffix, winner in uncached:
            self.cache[suffix] = (winner, three)
        return self.cache[key]

    def choice(self, decision: Decision, h: int) -> Words:
        """Distinguish abstention from an explicit End."""
        if not decision.n:
            return (2**32 - 1,) * 6
        return self.reply(decision.column if h == 1 else decision.whole)

    def openings(self) -> Iterator[Opening]:
        """Check paragraph overlap and author novelty from the raw rows."""
        i = 0
        for page, row in self.dev:
            width = min(32, len(row))
            clear = not any(
                self.present(row[j : j + width]) for j in range(len(row) - width + 1)
            )
            for cut in range(1, len(row) + 1):
                q = row[:cut]
                truth = (row[cut : cut + 6] + (0,) * 6)[:6]
                one, three = self.controls(q)
                fresh = truth[-1] != 0 and not self.present(truth)
                joined = (
                    cut >= 5
                    and truth[0] != 0
                    and not self.present(row[cut - 5 : cut + 1])
                )
                yield Opening(i, page, q, truth, one, three, clear, fresh, joined)
                i += 1
