"""Separate choosing an alignment, deciding to return X and placing it."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.recurrence.single.checks.evidence import Materials
from ai.training.recurrence.single.checks.verify import switch

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.single.checks.evidence import Aligned, Turn
    from ai.training.recurrence.single.checks.literal import Words


@dataclass
class Pair:
    """Compare the designated reply with one other on the same cuts."""

    both: int = 0
    gain: int = 0
    loss: int = 0
    net: Counter[int] = field(default_factory=Counter)

    def add(self, row: int, *, hit: bool, other: bool) -> None:
        """Track paired gains and losses without counting shared hits twice."""
        if hit and other:
            self.both += 1
        elif hit:
            self.gain += 1
            self.net[row] += 1
        elif other:
            self.loss += 1
            self.net[row] -= 1

    def counts(self) -> tuple[int, ...]:
        """Count pages with positive or negative net changes."""
        return (
            self.gain,
            self.loss,
            sum(x > 0 for x in self.net.values()),
            sum(x < 0 for x in self.net.values()),
        )


@dataclass
class Group:
    """Track exact sixes and preserve the clustering of positions on each page."""

    cuts: int = 0
    previous: int = -1
    pages: int = 0
    hits: int = 0
    hit_pages: set[int] = field(default_factory=set)
    distinct: set[Words] = field(default_factory=set)
    tests: list[Pair] = field(default_factory=lambda: [Pair() for _ in range(4)])

    def add(self, t: Turn, d: Aligned) -> None:
        """Use all votes as offered, even when the primary rule would keep One."""
        row = t.page.number
        self.cuts += 1
        self.pages += row != self.previous
        self.previous = row
        good = d.site.changed == t.truth
        if good:
            self.hits += 1
            self.hit_pages.add(row)
            self.distinct.add(t.truth)
        choices = (t.one, d.reverse, d.literal.plain, d.literal.changed)
        for alternative, pair in zip(choices, self.tests, strict=True):
            pair.add(row, hit=good, other=alternative == t.truth)

    def counts(self) -> tuple[int, ...]:
        """Include absolute hit totals as well as paired disagreements."""
        if any(p.gain + p.both != self.hits for p in self.tests):
            raise ValueError("Inconsistent paired totals")
        return (
            self.cuts,
            self.pages,
            len(self.hit_pages),
            len(self.distinct),
            *(p.both + p.loss for p in self.tests),
            self.hits,
            *(x for p in self.tests for x in p.counts()),
        )


def overlap(d: Aligned) -> str:
    """Distinguish exact P at an aligned site from a coincidence elsewhere."""
    if d.exact:
        return "exact"
    return "elsewhere" if d.present else "absent"


def comparison(a: int, b: int) -> str:
    """Classify the first position count relative to the second."""
    if a > b:
        return "longer"
    return "equal" if a == b else "shorter"


def shift(d: Aligned) -> str:
    """Compare the places at which the two voting rules insert X."""
    i, j = d.site.delay, d.literal.delay
    if i == j:
        return "neither" if i == 6 else "same"
    if i == 6:
        return "after_only"
    return "move_only" if j == 6 else "different"


def opening(d: Aligned, sources: Materials) -> str:
    """Separate a familiar X, new combination and new spelling actually used."""
    missing = {i for i, w in enumerate(d.x) if w in sources.unfamiliar}
    if sources.seen[d.x][1]:
        if missing:
            raise ValueError("Known X contains an unfamiliar word")
        return "familiar"
    if not missing:
        return "combination"
    return "transmitted" if min(missing) + d.site.delay < 6 else "unwritten"


def returns(t: Turn, d: Aligned, sources: Materials) -> Iterator[str]:
    """Characterize a return before asking whether its six-token answer occurred."""
    x = opening(d, sources)
    w = len(d.x)
    h = d.site.delay
    form = "whole" if h + w <= 6 else "part"
    yield "return"
    yield f"return.P.{overlap(d)}"
    yield f"return.{form}"
    yield f"return.{form}.X.{x}"
    yield f"return.{form}.width.{comparison(w, len(d.site.y))}"
    if not sources.seen[t.truth][1]:
        yield f"new.return.{form}"
        yield f"new.return.{form}.X.{x}"
    if h + w >= 6:
        return
    yield "tail"
    if not d.present:
        yield "tail.P.absent"
        if not sources.seen[d.x][1]:
            yield "tail.PX.absent"
    if t.page.clear and not d.present:
        yield "clear.tail.P.absent"
        if not sources.seen[d.x][1]:
            yield "clear.tail.PX.absent"
        if not sources.seen[t.truth][1]:
            yield "clear.new.tail.P.absent"
            if not sources.seen[d.x][1]:
                yield "clear.new.tail.PX.absent"


def labels(t: Turn, d: Aligned, sources: Materials) -> Iterator[str]:
    """Use all eligible positions, then distinguish rules and outcome screens."""
    use = switch(t, d)
    mode = "return" if d.moving() else "literal"
    size = comparison(d.length, t.width)
    p = overlap(d)
    fresh = not sources.seen[t.truth][1]
    yield "eligible"
    yield f"P.{p}"
    yield f"L.{size}"
    yield f"L.{size}.{mode}"
    yield f"L.{size}.P.{p}"
    yield f"step.{shift(d)}"
    if not (d.tied or d.literal_tied):
        yield "eligible.untied_aligned"
        if not t.tied:
            yield "eligible.untied_all"
    if fresh:
        yield "new.eligible"
    if not use:
        yield "keep"
        return
    yield "switch"
    yield f"switch.{mode}"
    yield f"switch.step.{shift(d)}"
    yield f"switch.L.{size}"
    yield f"switch.P.{p}"
    yield "switch.single_site" if t.sites == 1 else "switch.several_sites"
    if not (d.tied or d.literal_tied):
        yield "switch.untied_aligned"
        if not t.tied:
            yield "switch.untied_all"
    if t.page.clear:
        yield "clear.switch"
    if fresh:
        yield "new.switch"
        if t.page.clear:
            yield "clear.new.switch"
    if d.moving():
        yield from returns(t, d, sources)


@dataclass
class First:
    """Mark each first opportunity before looking at length or correctness."""

    page: int = -1
    used: int = -1
    move: int = -1
    events: set[tuple[int, int]] = field(default_factory=set)

    def take(self, t: Turn, d: Aligned) -> Iterator[str]:
        """Keep distinct first eligible, first switch and first return samples."""
        row = t.page.number
        if self.page != row:
            self.page = row
            self.events.clear()
            yield "first.eligible"
        if switch(t, d) and self.used != row:
            self.used = row
            yield "first.switch"
            if d.moving():
                yield "first.switch.return"
        if d.moving():
            if self.move != row:
                self.move = row
                yield "first.return"
            position = (t.cut + d.site.delay, len(d.x))
            if position not in self.events:
                self.events.add(position)
                yield "first.event"


def report(groups: dict[str, Group]) -> None:
    """Include repeated openings and first opportunities in the same format."""
    names = ("one", "reversed", "literal", "after")
    print(
        "group cuts pages hit_pages strings",
        *names,
        "move",
        *(f"{name}_{k}" for name in names for k in ("gained", "lost", "up", "down")),
    )
    for key, g in sorted(groups.items()):
        print(key, *g.counts())


def run(split: str) -> None:
    """Record one row per panel after replaying the issued replies."""
    groups: dict[str, Group] = defaultdict(Group)
    first = First()
    sources = Materials(split)
    for t in sources.turns():
        d = t.aligned
        if d is None:
            continue
        chosen = list(first.take(t, d))
        if 0 in t.truth:
            continue
        for name in labels(t, d, sources):
            groups[name].add(t, d)
        for name in chosen:
            groups[name].add(t, d)
            if not sources.seen[t.truth][1]:
                groups["new." + name].add(t, d)
    report(groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
