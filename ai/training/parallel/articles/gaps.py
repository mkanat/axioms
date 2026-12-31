"""Try a second change at a fixed distance from a transferred interval."""

from __future__ import annotations

from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.choices import prior
from ai.training.parallel.articles.history.donor import candidate, contexts, donors
from ai.training.parallel.articles.history.select import best
from ai.training.parallel.articles.origins import END, LIMIT, SUFFIX
from ai.training.parallel.articles.propose import horizon, parts, slots

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt

GAP = 3
WIDTH = 3


class Probe(NamedTuple):
    """Place a variable part on one side of a known Collection."""

    omit: Row
    direction: int
    opposite: Row
    fixed: Row
    outside: Row

    def line(self) -> str:
        """Keep the spelling order in each observed stretch, even looking left."""
        return "\t".join(
            (
                " ".join(self.omit),
                str(self.direction),
                " ".join(self.opposite),
                " ".join(self.fixed),
                " ".join(self.outside),
            )
        ).casefold()

    def with_mass(self, fixed: Row) -> Probe:
        """Replace just the prior origin with the one from the new paragraph."""
        return Probe(self.omit, self.direction, self.opposite, fixed, self.outside)


class Change(NamedTuple):
    """Name a second interval and its neighbors at the new origin."""

    position: int
    previous: Row
    before: Probe
    after: Probe

    def place(self, proposed: Row, x: Row) -> Row:
        """Retain the remainder of the provisional tail following a substitution."""
        i = self.position
        return horizon(proposed[:i] + x + proposed[i + len(self.previous) :])


class Origin(NamedTuple):
    """One occurrence of a transferred Mass after recomposition."""

    q: Prompt
    full: Row
    old: Row
    start: int
    stop: int


class Seed(NamedTuple):
    """A single proposed recurrence or an independently selected row."""

    q: Prompt
    answer: Row

    def full(self) -> Row:
        """Keep additional donor positions for expansions and contractions."""
        locs = slots(self.q)
        return tuple(chain.from_iterable(parts(self.q, locs, prior(locs))))

    def explore(self) -> Iterator[Change]:
        """Try a changed occupant outside the transferred portions."""
        q = self.q
        locs = slots(q)
        values = prior(locs)
        pieces = tuple(parts(q, locs, values))
        full = tuple(chain.from_iterable(pieces))
        if horizon(full) != self.answer:
            return
        for j, s in enumerate(locs):
            if s.width != len(s.old):
                continue
            a = sum(map(len, pieces[: 2 * j + 1]))
            b = a + len(s.new)
            if b > LIMIT or s.old == s.new:
                continue
            yield from spans(
                Origin(q, full, s.old, a, b), len(pieces[2 * j]), len(pieces[2 * j + 2])
            )


def region(origin: Origin, i: int, j: int) -> Change:
    """Use one opposite position and the two nearest positions beyond the gap."""
    q, full, x, a, b = origin
    left = q.start + full[: min(i, a)]
    right = (*full[max(j, b) :], END)
    if i < a:
        fixed = full[j:a] + x
        probe = Probe(q.start[-SUFFIX:], -1, right[:1], fixed, left[-2:])
        new = full[j:b]
    else:
        fixed = x + full[b:i]
        probe = Probe(q.start[-SUFFIX:], 1, left[-1:], fixed, right[:2])
        new = full[a:i]
    return Change(i, full[i:j], probe, probe.with_mass(new))


def spans(origin: Origin, p: int, r: int) -> Iterator[Change]:
    """Preserve up to three intervening positions and both boundaries."""
    _, full, _, a, b = origin
    for start, stop in ((a - p, a), (b, min(LIMIT, b + r))):
        for i in range(start, stop):
            for j in range(i + 1, min(stop, i + WIDTH) + 1):
                if max(a - j, i - b) <= GAP and all(w.isalpha() for w in full[i:j]):
                    yield region(origin, i, j)


def attempts(split: str) -> Iterator[tuple[Seed, Seed]]:
    """Try the original row and the strongest row with help from its peers."""
    for q, earlier in contexts(split):
        top, answer = best(donors(q, earlier))
        yield Seed(q, candidate(q).reuse), Seed(top.prompt, answer)


def probes(split: str) -> Iterator[str]:
    """Generate every signed question from visible text only."""
    for seeds in attempts(split):
        for seed in set(seeds):
            for change in seed.explore():
                yield change.before.line()
                yield change.after.line()
