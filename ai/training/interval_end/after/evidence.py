"""Realign at the closing Mass and count positions after the completed Collection."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.collect import training
from ai.training.interval_end.observations import NONE, Direct
from ai.training.interval_end.roles import confirmed
from ai.training.interval_end.write import STEPS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.interval_end.observations import Columns
    from ai.training.interval_end.roles import Key

type Part = tuple[int, ...]


class Span(NamedTuple):
    """One interior and positions after the endpoint, stopped at paragraph End."""

    book: int
    gap: Part
    rest: Part
    role: int


class Pattern(NamedTuple):
    """Compare the common column to four restricted ones and two alignments by identity."""

    pooled: Direct
    width: dict[int, Direct]
    start: dict[int, Direct]
    end: dict[int, Direct]
    role: dict[int, Direct]
    match: Direct
    reverse: Direct


def winner(cases: list[Span], j: int) -> Direct:
    """Require eight sightings of the Collection and a winner in two books."""
    if len(cases) < 8:
        return NONE
    counts = Counter(s.rest[j] for s in cases)
    t = min(counts, key=lambda t: (-counts[t], t))
    if counts[t] < 2 or len({s.book for s in cases if s.rest[j] == t}) < 2:
        return NONE
    return Direct(t, counts[t], len(cases))


def restricted(cases: list[Span], j: int, field: str) -> dict[int, Direct]:
    """Count separate columns according to one property of the original gap."""
    groups: dict[int, list[Span]] = defaultdict(list)
    for s in cases:
        if field == "width":
            key = len(s.gap)
        elif field == "start":
            key = s.gap[0]
        elif field == "end":
            key = s.gap[-1]
        elif not s.role:
            continue
        else:
            key = s.role
        groups[key].append(s)
    return {
        key: v
        for key, sub in groups.items()
        if len(sub) >= 8 and (v := winner(sub, j)).size
    }


def agreement(
    cases: list[Span], j: int, letters: list[bool], *, reverse: bool
) -> Direct:
    """Count identical Masses at corresponding interior and subsequent positions."""
    i = -j - 1 if reverse else j
    opportunities = [s for s in cases if len(s.gap) > j and letters[s.gap[i]]]
    matched = [s for s in opportunities if s.rest[j] == s.gap[i]]
    if (
        len(matched) < 4
        or len({s.book for s in matched}) < 3
        or len({s.gap[i] for s in matched}) < 3
    ):
        return NONE
    return Direct(0, len(matched), len(opportunities))


def learn(pool: list[Span], tail: Part, letters: list[bool]) -> Pattern:
    """Keep a witness for the entire emitted sequence, allowing the original gap to vary."""
    k = len(tail)
    seen = [s for s in pool if len(s.rest) > k and s.rest[:k] == tail]
    return Pattern(
        winner(seen, k),
        restricted(seen, k, "width"),
        restricted(seen, k, "start"),
        restricted(seen, k, "end"),
        restricted(seen, k, "role"),
        agreement(seen, k, letters, reverse=False),
        agreement(seen, k, letters, reverse=True),
    )


def strong(c: Columns) -> Iterator[Key]:
    """Keep the parent's restricted origins independent of the requested width."""
    for (a, b), by_distance in c.intervals.items():
        for row in by_distance[2]:
            if row.strong:
                yield a, b, row.z


def by_endpoint(pool: list[Span], tail: Part, result: dict[Part, Direct]) -> None:
    """Use every witnessed closure of the same z, ignoring which U it closed."""
    if len(pool) < 8:
        return
    k = len(tail)
    if (best := winner(pool, k)).size:
        result[tail] = best
    if k == STEPS - 2:
        return
    groups: dict[int, list[Span]] = defaultdict(list)
    for s in pool:
        if len(s.rest) > k + 1:
            groups[s.rest[k]].append(s)
    for t, examples in groups.items():
        by_endpoint(examples, (*tail, t), result)


class Memory:
    """Keep the observed U…z spans. No development or reserved positions enter."""

    def __init__(self, c: Columns) -> None:
        """Collect only confirmed observations from B."""
        self.c = c
        self.starts = [p for _, p in training()]
        self.letters = [w.isalpha() for w in c.table.words]
        self.spans: dict[Key, list[Span]] = {}
        self.memo: dict[tuple[Key, Part], Pattern] = {}
        self.ends: set[int] = set()
        self.origins: set[tuple[int, int]] = set()
        self.any: dict[int, dict[Part, Direct]] = defaultdict(dict)
        self.lengths: dict[Key, set[int]] = {}
        captured: dict[int, dict[int, Span]] = defaultdict(dict)
        for key in strong(c):
            z = key[2]
            spans = []
            for pos, d in confirmed(c.table, key):
                item = self.observe(pos, d, z)
                spans.append(item)
                captured[z][pos + d] = item
            self.spans[key] = spans
            self.lengths[key] = {len(s.gap) for s in spans}
            self.ends.add(z)
            self.origins.add(key[:2])
        for z, unique in captured.items():
            by_endpoint(list(unique.values()), (), self.any[z])

    def observe(self, p: int, d: int, z: int) -> Span:
        """Align the d-1 interior positions and the next five after z."""
        t = self.c.table.text
        after = tuple(t[p + d + 1 : p + d + STEPS])
        if 0 in after:
            after = after[: after.index(0) + 1]
        gap = tuple(t[p + 1 : p + d])
        role = self.c.roles.categories(gap[-1], z)[0] if self.letters[gap[-1]] else 0
        return Span(bisect_right(self.starts, p), gap, after, role)

    def pattern(self, key: Key, tail: Part) -> Pattern:
        """Lazily count each new alignment among the same fixed observations."""
        if (key, tail) not in self.memo:
            self.memo[(key, tail)] = learn(self.spans[key], tail, self.letters)
        return self.memo[(key, tail)]
