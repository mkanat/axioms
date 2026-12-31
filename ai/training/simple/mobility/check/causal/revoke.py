"""Re-evaluate a proposed correspondence after removing origins or a page."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.check.causal.paths import reaches, required

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.check.causal.paths import (
        Exchange,
        Graph,
        Lesson,
        Placement,
    )


class Change(NamedTuple):
    """Ban directed teaching pairs globally, or omit a complete paired page."""

    banned: frozenset[Exchange] = frozenset()
    page: int | None = None


class Case(NamedTuple):
    """Track distinct roles at each depth and every contributing page."""

    goal: Lesson
    prior: tuple[Lesson, ...]
    seeds: frozenset[Exchange]
    intermediate: frozenset[Exchange]
    sources: frozenset[int]
    final: frozenset[int]

    @classmethod
    def trace(cls, graph: Graph, goal: Lesson) -> Case:
        """Order dependencies so all possible teachers come before their uses."""
        nodes = required(graph, goal) - {goal}
        prior = tuple(sorted(nodes, key=lambda n: (n.classes.bit_count(), n)))
        seeds = frozenset(n.pair for n in nodes if n.classes.bit_count() == 1)
        intermediate = frozenset(n.pair for n in nodes if n.classes.bit_count() == 2)
        sources = frozenset(s.place.page for n in nodes for s in graph[n])
        final = frozenset(s.place.page for s in graph[goal])
        return cls(goal, prior, seeds, intermediate, sources, final)

    def changes(self) -> Iterator[Change]:
        """Try every subset of earlier pairs, then every single row omission."""
        choices = sorted(self.seeds | self.intermediate)
        for k in range(len(choices) + 1):
            for picked in combinations(choices, k):
                yield Change(banned=frozenset(picked))
        for p in sorted(self.sources | self.final):
            yield Change(page=p)


def remaining(graph: Graph, case: Case, change: Change) -> tuple[Placement, ...]:
    """Update two levels of teaching decisions before observing the final sites."""
    live: set[Lesson] = set()

    def kept(node: Lesson) -> Iterator[Placement]:
        for site in graph[node]:
            if site.place.page != change.page and (
                not site.via or any(v in live for v in site.via)
            ):
                yield site.place

    for n in case.prior:
        if n.pair not in change.banned and reaches(kept(n), 2):
            live.add(n)
    return tuple(kept(case.goal))
