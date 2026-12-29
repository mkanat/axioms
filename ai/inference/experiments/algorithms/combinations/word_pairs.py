"""Compare Agreement and two-term matching on the Space AI word record."""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiment.

from __future__ import annotations

import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.cases import Case, words
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Point, Query, Row
    from ai.inference.experiments.algorithms.combinations.runner import Suite


class Pairs:
    """Use when two distinct members compare two other individual Entities."""

    def __init__(self, rows: list[Row], *, cross: bool, closure: bool = False) -> None:
        """Share the same graph between Agreement and matching."""
        self.search = Closure(rows) if closure else Search(rows)
        self.fallback = Matching(self.search)
        self.cross = cross

    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """On an Agreement miss either use ordinary matching or test the other pairing."""
        p, q = cast("tuple[int, int]", subject)
        a, b = cast("int", first), cast("int", second)
        left = self.search.answer(p, a, b)
        if len(left) == 1:
            right = self.search.answer(q, a, b)
            if len(right) == 1:
                x, y = next(iter(left)), next(iter(right))
                if x * y >= 0:
                    return frozenset({x or y})
        if not self.cross:
            return self.fallback.answer(subject, first, second)
        reach = self.search.reachable
        forward = reach((p, a), (q, b)) and reach((q, a), (p, b))
        reverse = reach((q, b), (p, a)) and reach((p, b), (q, a))
        if forward:
            return frozenset({0 if reverse else -1})
        return frozenset({1}) if reverse else frozenset({-1, 0, 1})


def suites(rows: list[Row]) -> dict[str, Suite]:
    """Sample pairs with common alternatives and pairs with one arbitrary member."""
    groups: dict[tuple[int, int], set[int]] = defaultdict(set)
    labels: set[int] = set()
    for p, a, b, _ in rows:
        labels.update((p, a, b))
        groups[(min(a, b), max(a, b))].add(p)
    population = sorted(labels)
    shared = [
        ((p, q), a, b)
        for (a, b), members in groups.items()
        for p, q in combinations(sorted(members), 2)
    ]

    def generate(seed: int, *, randomize: bool) -> Case:
        rng = Random(seed)
        questions: list[Query] = []
        for members, a, b in rng.sample(shared, 1000):
            p, q = members
            if randomize:
                if rng.randrange(2):
                    p = q
                q = rng.choice(population)
                while q in {a, b, p}:
                    q = rng.choice(population)
            questions.append(((p, q), a, b))
        return Case(list(rows), questions, [frozenset()] * len(questions))

    def cohort(*, randomize: bool) -> Suite:
        return (
            lambda seed: generate(seed, randomize=randomize),
            {
                "Ideals": lambda c: Ideals(Closure(cast("list[Row]", c.facts))),
                "Matching": lambda c: Matching(Search(cast("list[Row]", c.facts))),
                "Agreement": lambda c: Pairs(cast("list[Row]", c.facts), cross=False),
                "Cross": lambda c: Pairs(cast("list[Row]", c.facts), cross=True),
            },
        )

    return {"shared": cohort(randomize=False), "random": cohort(randomize=True)}


if __name__ == "__main__":
    run(suites(words(Path(sys.argv[1]))), Path(__file__).with_suffix(".csv"), 27837)
