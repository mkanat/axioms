"""Recompute exact Closest Rank choices from a compact graph of direct answers."""

from __future__ import annotations

import argparse
from random import Random
from typing import TYPE_CHECKING

from heuristic import Strategy
from similarity import (
    check_answer,
    compare,
    differences,
    random_ranks,
    set_bits,
    verify_successors,
)

if TYPE_CHECKING:
    from similarity import Difference, Question


class Graph:
    """Store one n-bit mask per ordered pair of different Entities in each direction."""

    def __init__(self, n: int) -> None:
        """At A, bit C in row B represents the edge from AB to AC."""
        self.n: int = n
        self.pairs: list[Difference] = differences(n)
        self.ids: dict[Difference, int] = {}
        for i, (a, b) in enumerate(self.pairs):
            self.ids[(a, b)] = self.ids[(b, a)] = i
        self.forward: dict[Difference, int] = dict.fromkeys(self.ids, 0)
        self.backward: dict[Difference, int] = self.forward.copy()

    def record(self, i: int, j: int, answer: int) -> None:
        """Record one comparison, adding both directions for a tie."""
        check_answer(answer)
        a, b = self.pairs[i]
        c, d = self.pairs[j]
        if a not in {c, d}:
            a, b = b, a
        other = d if c == a else c
        if a not in {c, d} or i == j:
            raise ValueError("Expected two differences sharing one Entity")
        if answer <= 0:
            self.forward[(a, b)] |= 1 << other
            self.backward[(a, other)] |= 1 << b
        if answer >= 0:
            self.forward[(a, other)] |= 1 << b
            self.backward[(a, b)] |= 1 << other

    def reachable(self, source: int, edges: dict[Difference, int]) -> set[int]:
        """Follow paths from one difference, including paths through disjoint pairs."""
        seen = {source}
        stack = [source]
        while stack:
            a, b = self.pairs[stack.pop()]
            for x, y in ((a, b), (b, a)):
                for z in set_bits(edges[(x, y)]):
                    j = self.ids[(x, z)]
                    if j not in seen:
                        seen.add(j)
                        stack.append(j)
        return seen

    def choose(self) -> Question | None:
        """Score each difference, comparing it with earlier ones while paths are known."""
        scores: list[int] = []
        best: tuple[int, int, int] | None = None
        for j, (a, b) in enumerate(self.pairs):
            larger = self.reachable(j, self.forward)
            smaller = self.reachable(j, self.backward)
            score = len(larger) - len(smaller)
            scores.append(score)
            for x in (a, b):
                for z in range(self.n):
                    if x == z:
                        continue
                    i = self.ids[(x, z)]
                    if i < j and i not in larger and i not in smaller:
                        candidate = abs(scores[i] - score), i, j
                        if best is None or candidate < best:
                            best = candidate
        return None if best is None else (best[1], best[2])


def check(n: int, trials: int) -> None:
    """Match every choice and all final reachability against the dense implementation."""
    rng = Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible trials
    strategy = Strategy(n)
    for levels in (None, 5, 1):
        for _ in range(trials):
            run_trial(
                strategy, Graph(n), random_ranks(rng, len(strategy.differences), levels)
            )
    print(n, 3 * trials, "matching traces")


def run_trial(strategy: Strategy, graph: Graph, ranks: list[int]) -> None:
    """Check one ordering of the differences."""

    def ask(first: Difference, second: Difference) -> int:
        i, j = graph.ids[first], graph.ids[second]
        if graph.choose() != (i, j):
            raise ValueError("Question mismatch")
        answer = compare(ranks[i], ranks[j])
        graph.record(i, j, answer)
        return answer

    _, dense = strategy.run(ask)
    verify_successors(dense, ranks, strategy.questions)
    if graph.choose() is not None:
        raise ValueError("Unfinished search")
    for i, mask in enumerate(dense):
        if graph.reachable(i, graph.forward) != set(set_bits(mask)):
            raise ValueError("Closure mismatch")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, default=8, nargs="?")
    parser.add_argument("--trials", type=int, default=10)
    args = parser.parse_args()
    check(args.n, args.trials)
