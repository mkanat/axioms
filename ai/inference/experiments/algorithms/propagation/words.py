"""Ask new Collection questions about the unchanged Space AI word decisions.

Given four distinct words, compare (A,C) with (B,C) and (A,D). The two
displacements are half AB and half CD. The graph therefore answers directly,
even if the two differences have no common endpoint. This specialization
requires a record consisting entirely of individual comparison decisions.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded trials.
from __future__ import annotations

import os
from collections import deque
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.cases import Case, words
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.cases import Point, Query, Row
    from ai.inference.experiments.algorithms.combinations.runner import Suite

type Pair = tuple[int, int]
type Edges = dict[Pair, dict[Pair, int]]


def _pair(p: Point) -> Pair:
    if isinstance(p, tuple) and isinstance(p[0], int) and isinstance(p[1], int):
        return p[0], p[1]
    raise ValueError("Expected a pair of individual Entities")


class Disjoint:
    """Recognize the comparison even if participants list their members in reverse."""

    def __init__(self, graph: Search | Closure) -> None:
        """Use either graph index."""
        self.graph = graph

    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Check the shape and ask about both paths through the same index."""
        p, x, y = _pair(subject), _pair(first), _pair(second)
        if len(set(x + y)) != 4 or not (
            (p[0] in x and p[1] in y) or (p[1] in x and p[0] in y)
        ):
            raise ValueError("Expected one shared member on each side")
        a, b = set(p) ^ set(x)
        c, d = set(p) ^ set(y)
        before = self.graph.reachable((a, b), (c, d))
        after = self.graph.reachable((c, d), (a, b))
        if before:
            return frozenset({0 if after else -1})
        return frozenset({1}) if after else frozenset({-1, 0, 1})


def _edges(rows: list[Row]) -> Edges:
    """Orient each premise from shorter to longer and mark strict steps."""
    out: Edges = {}
    for p, a, b, v in rows:
        x, y = (min(p, a), max(p, a)), (min(p, b), max(p, b))
        out.setdefault(x, {})
        out.setdefault(y, {})
        if v <= 0:
            out[x][y] = v
        if v >= 0:
            out[y][x] = -v
    return out


def _reference(edges: Edges, x: Pair, y: Pair) -> frozenset[int]:
    """Independently follow signed paths on the original rows, outside the timer."""
    for source, goal, sign in ((x, y, -1), (y, x, 1)):
        seen = {source}
        pending = deque([(source, 0)])
        while pending:
            node, strict = pending.popleft()
            for other, step in edges[node].items():
                if other == goal:
                    return frozenset({sign if strict or step else 0})
                if other not in seen:
                    seen.add(other)
                    pending.append((other, strict or step))
    return frozenset({-1, 0, 1})


def _batch(
    rows: list[Row], edges: Edges, pairs: list[tuple[Pair, Pair]], rng: Random
) -> Case:
    """Randomize member positions and comparison orientation in every question."""
    questions: list[Query] = []
    expected: list[frozenset[int]] = []

    def permute(a: int, b: int) -> Pair:
        return (a, b) if rng.randrange(2) else (b, a)

    for x, y in pairs:
        a, b = permute(*x)
        c, d = permute(*y)
        subject, left, right = permute(a, c), permute(b, c), permute(a, d)
        if rng.randrange(2):
            questions.append((subject, left, right))
            expected.append(_reference(edges, x, y))
        else:
            questions.append((subject, right, left))
            expected.append(_reference(edges, y, x))
    return Case(list(rows), questions, expected, complete=True)


def suites() -> dict[str, Suite]:
    """Resample disjoint comparisons from a fixed individual word record.

    'linked' samples 1,000 and 'batch' samples 3,000 without replacement
    from 7,489 unordered disjoint comparisons having two-step proofs.
    'random' draws 1,000 independent
    pairs of observed differences conditioned on four distinct words.
    """
    default = Path.home() / "projects/space-ai/space/words.csv"
    rows = words(Path(os.environ.get("SPACE_AI_WORDS", default)))
    edges = _edges(rows)
    observed = sorted(edges)
    implied = sorted(
        {
            (min(x, y), max(x, y))
            for x in edges
            for shared in edges[x]
            for y in edges[shared]
            if set(x).isdisjoint(y)
        }
    )

    def linked(seed: int, count: int) -> Case:
        rng = Random(seed)
        return _batch(rows, edges, rng.sample(implied, count), rng)

    def random_pairs(seed: int) -> Case:
        rng = Random(seed)
        pairs: list[tuple[Pair, Pair]] = []
        while len(pairs) < 1000:
            x, y = rng.sample(observed, 2)
            if set(x).isdisjoint(y):
                pairs.append((x, y))
        return _batch(rows, edges, pairs, rng)

    methods: dict[str, Setup] = {
        "Matching": lambda c: Matching(Search(cast("list[Row]", c.facts))),
        "Indexed": lambda c: Matching(Closure(cast("list[Row]", c.facts))),
        "Ideals": lambda c: Ideals(Closure(cast("list[Row]", c.facts))),
        "Search": lambda c: Disjoint(Search(cast("list[Row]", c.facts))),
        "Closure": lambda c: Disjoint(Closure(cast("list[Row]", c.facts))),
    }
    return {
        "linked": (lambda seed: linked(seed, 1000), methods),
        "batch": (lambda seed: linked(seed, 3000), methods),
        "random": (random_pairs, methods),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31008)
