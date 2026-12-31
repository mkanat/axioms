"""Score actual and proposed later positions of the opening Collection."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.recurrence.ledger import DATA, clean, load, numbers, records
from ai.training.recurrence.suffix.open.score import parse
from ai.training.recurrence.suffix.open.write import OUTPUT
from ai.training.recurrence.suffix.returns.audit import legal
from ai.training.recurrence.suffix.write import INDEX, SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.suffix.open.score import Return


class Event(NamedTuple):
    """A later occurrence or prediction, with nested widths distinguished."""

    row: int
    position: int
    width: int


def opportunities(r: int, text: Seq, widths: Seq) -> Iterator[tuple[Event, range]]:
    """Enumerate actual returns and all cuts that can put them in the next six."""
    for p in range(2, len(text)):
        if text[p] != text[0]:
            continue
        for w in widths:
            start = max(w + 1, p + w - 6)
            stop = min(p, len(text) - 6)
            if start <= stop and text[p : p + w] == text[:w]:
                yield Event(r, p, w), range(start, stop + 1)


class Training(NamedTuple):
    """Retrieve the first witness of a marked vote directly from the text."""

    starts: memoryview[int]
    text: memoryview[int]
    first_new: int

    def substitute(self, c: Return, x: Seq) -> Seq:
        """Require exact recovery of the original donor reply at equal widths."""
        m = c.marker
        p, d = c.original[3:5]
        if d != m.width:
            return ()
        a = self.starts[bisect_right(self.starts, p) - 1]
        z = tuple(self.text[a : a + d])
        reply = tuple(self.text[p + 1 : p + 7])
        if 0 in reply:
            reply = reply[: reply.index(0) + 1]
        if reply != m.proposal[: m.step] + z + m.proposal[m.step + d :]:
            raise ValueError("Different original reply")
        return () if z == x else reply


class Comparison(NamedTuple):
    """One proposed location for which both X and the reference fit."""

    event: Event
    h: int
    places: tuple[bool, ...]
    exact: bool
    alternate: Seq
    truth: Seq

    @classmethod
    def make(cls, t: Training, r: int, q: int, text: Seq, c: Return) -> Comparison:
        """Read X at every possible start before choosing the comparison."""
        m = c.marker
        w, h = m.width, m.step
        x = text[:w]
        truth = text[q : q + 6]
        if q <= w or len(truth) != 6 or h + w > 6 or m.proposal[h : h + w] != x:
            raise ValueError("Ineligible placement")
        places = tuple(truth[j : j + w] == x for j in range(7 - w))
        return cls(
            Event(r, q + h, w),
            h,
            places,
            truth == m.proposal,
            t.substitute(c, x),
            truth,
        )


@dataclass
class Table:
    """Paired placement comparisons, separately counting net page changes."""

    n: int = 0
    hits: int = 0
    exact: int = 0
    any_hit: int = 0
    multiple: int = 0
    rotated: int = 0
    remaining: int = 0
    alternatives: int = 0
    pages: Counter[int] = field(default_factory=Counter)
    substitutions: int = 0
    own: int = 0
    other: int = 0
    own_six: int = 0
    other_six: int = 0

    def add(self, c: Comparison) -> None:
        """Rotate once and also enumerate all other legal offsets."""
        r, _, w = c.event
        h = c.h
        k = sum(c.places)
        hit = c.places[h]
        shifted = c.places[(h + 1) % len(c.places)]
        self.n += 1
        self.hits += hit
        self.rotated += shifted
        self.exact += c.exact
        self.any_hit += k > 0
        self.multiple += k > 1
        self.remaining += k - int(hit)
        self.alternatives += len(c.places) - 1
        self.pages[r] += int(hit) - int(shifted)
        if c.alternate:
            self.substitutions += 1
            self.own += hit
            self.other += c.alternate[h : h + w] == c.truth[h : h + w]
            self.own_six += c.exact
            self.other_six += c.alternate == c.truth

    def values(self) -> Seq:
        """All successes are literal, including repeated positions."""
        return (
            self.n,
            self.hits,
            self.exact,
            self.any_hit,
            self.multiple,
            self.rotated,
            self.remaining,
            self.alternatives,
            sum(x > 0 for x in self.pages.values()),
            sum(x < 0 for x in self.pages.values()),
            self.substitutions,
            self.own,
            self.other,
            self.own_six,
            self.other_six,
        )


def extent(items: set[Event]) -> Seq:
    """Count widths, positions and pages with at least one such event."""
    return len(items), len({x[:2] for x in items}), len({x.row for x in items})


@dataclass
class Panel:
    """Keep the first activation before checking either six-token requirement."""

    offered: set[Event] = field(default_factory=set)
    possible: set[Event] = field(default_factory=set)
    first: set[Event] = field(default_factory=set)
    recovered: set[Event] = field(default_factory=set)
    tables: dict[str, Table] = field(default_factory=lambda: defaultdict(Table))

    def observe(self, t: Training, r: int, q: int, row: Seq, c: Return) -> None:
        """Later predictions of an event can improve coverage but never replace its first."""
        m = c.marker
        event = Event(r, q + m.step, m.width)
        early = event not in self.offered
        self.offered.add(event)
        if q + 6 > len(row) or m.step + m.width > 6:
            return
        item = Comparison.make(t, r, q, row, c)
        self.tables["every"].add(item)
        if item.places[item.h]:
            self.recovered.add(event)
        if not early:
            return
        if item.places[item.h]:
            self.first.add(event)
        self.tables["first"].add(item)
        self.tables[f"w{m.width}"].add(item)
        if m.width > 1:
            self.tables["longer"].add(item)
        if row[0] >= t.first_new:
            self.tables["unseen"].add(item)

    def report(self, name: str) -> None:
        """Confirm the recovered events are included in the independent reference counts."""
        if not self.first <= self.recovered <= self.possible:
            raise ValueError("Recovered a return outside the opportunity set")
        print(
            name,
            len(self.offered),
            *extent(self.possible),
            *extent(self.first),
            *extent(self.recovered),
        )
        for label, table in sorted(self.tables.items()):
            print(label, *table.values())


def samples(*, outside: bool, clear: bool) -> Iterator[str]:
    """Keep independent deduplication in each group."""
    yield "all"
    if outside:
        yield "outside"
    if clear:
        yield "all_clear"
        if outside:
            yield "outside_clear"


def run(split: str) -> None:
    """Read the writing ledger after it has been sealed."""
    v = load(split)
    t = Training(
        memoryview(mapped(INDEX / "starts")).cast("I"),
        memoryview(mapped(INDEX / "text")).cast("I"),
        v.first_new,
    )
    tags = clean(split)
    with (DATA / f"{split}.cuts").open(encoding="ascii") as raw:
        old = {numbers(line) for line in raw}
    chosen: dict[int, list[tuple[int, Return]]] = defaultdict(list)
    for d in records(OUTPUT / f"{split}.tsv"):
        if c := parse(d["own"]):
            chosen[int(d["row"])].append((int(d["cut"]), c))
    panels: dict[str, Panel] = defaultdict(Panel)
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as lines:
        for r, line in enumerate(lines):
            row = tuple(v.encode(line))
            for event, cuts in opportunities(r, row, legal(v, row[:5])):
                outside = any((r, q) not in old for q in cuts)
                for key in samples(outside=outside, clear=r in tags):
                    panels[key].possible.add(event)
            last = 0
            for q, c in chosen.pop(r, ()):
                if q <= last:
                    raise ValueError("Repeated or reversed cuts")
                last = q
                for key in samples(outside=(r, q) not in old, clear=r in tags):
                    panels[key].observe(t, r, q, row, c)
    if chosen:
        raise ValueError("Extra proposals")
    print("panel offered possible[e,p,r] first[e,p,r] recovered[e,p,r]")
    print(
        "group n placed exact anywhere multiple cyclic other_hits other_offsets pages+ pages- matched own donor own6 donor6"
    )
    for key, group in sorted(panels.items()):
        group.report(key)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=["dev", "test"])
    run(p.parse_args().split)
