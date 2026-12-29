"""Use disjoint distance orders from Collection decisions in a balanced solver.

Each vertex is an unordered pair. Balance permits us to compare two sums
exactly by matching when all the premises reduce to pair orders. If a premise
doesn't reduce, a match that forces an answer still holds, but a failed match
requires the full linear solver.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded inputs.
from __future__ import annotations

from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.matching import Matching, expand

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query, Row

type Pair = tuple[int, int]
type Edge = tuple[Pair, Pair, int]


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a < b else (b, a)


class _Search(Search):
    """Insert arbitrary order edges directly into the adjacency lists."""

    def __init__(self, edges: list[Edge]) -> None:
        super().__init__([])
        for u, v, sign in edges:
            if sign <= 0:
                self._edges.setdefault(u, []).append(v)
            if sign >= 0:
                self._edges.setdefault(v, []).append(u)


class _Closure(Closure):
    """Encode each vertex as (0, ID), then restore the original labels."""

    def __init__(self, edges: list[Edge]) -> None:
        labels: dict[Pair, int] = {}
        rows: list[Row] = []
        for u, v, sign in edges:
            a = labels.setdefault(u, len(labels) + 1)
            b = labels.setdefault(v, len(labels) + 1)
            rows.append((0, a, b, sign))
        super().__init__(rows)
        self._index = {uv: self._index[(0, i)] for uv, i in labels.items()}


class Disjoint:
    """Exact for balanced records and queries, assuming consistency."""

    def __init__(
        self, facts: list[Decision], *, closure: bool = True, retain: bool = True
    ) -> None:
        """Only use graph answers as proofs when irreducible premises remain."""
        self.extra = False
        self.facts = facts
        self.linear: Linear | None = None
        self.index: Search | Closure | None = None
        self.solver: Ideals | Matching | None = None
        edges: list[Edge] = []
        for p, x, y, sign in facts:
            if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
                edges.append((_pair(p, x), _pair(p, y), sign))
                continue
            left, right = expand(p, x, y)
            if not left and not right:
                continue
            if len(left) == len(right) == 1:
                # expand checks balance, hence the multiplicities are equal.
                edges.append((next(iter(left)), next(iter(right)), sign))
            elif not retain:
                self.linear = Linear(facts)
                return
            else:
                self.extra = True
        self.index = _Closure(edges) if closure else _Search(edges)
        self.solver = Ideals(self.index) if closure else Matching(self.index)

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Distinguish a complete order test from a sufficient proof."""
        if self.index is not None and self.solver is not None:
            if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
                result = self.index.answer(p, x, y)
            else:
                result = self.solver.answer(p, x, y)
            if not self.extra or len(result) == 1:
                return result
        if self.linear is None:
            self.linear = Linear(self.facts)
        return self.linear.answer(p, x, y)


def _question(u: Pair, v: Pair) -> Query:
    """Ask about two distances through a legitimate Similarity question."""
    a, b = u
    c, d = v
    if a in v:
        return a, b, d if a == c else c
    if b in v:
        return b, a, d if b == c else c
    return (a, c), (b, c), (a, d)


def _query(
    rng: Random, ids: range, score: dict[Pair, int], i: int, *, nested: bool
) -> tuple[Query, int]:
    if not nested:
        a, b, c, d = rng.sample(ids, 4)
        u, v = _pair(a, b), _pair(a if i % 2 else c, d)
        return _question(u, v), score[u] - score[v]
    x, y = rng.sample(ids, 2)
    diffs = {p: score[_pair(p, x)] - score[_pair(p, y)] for p in ids if p not in {x, y}}
    pool = list(diffs)
    if i % 2:
        sides = ([p for p in pool if diffs[p] <= 0], [p for p in pool if diffs[p] >= 0])
        pool = max(sides, key=len)
    a, b, c, d = rng.sample(pool, 4)
    return (((a, b), (c, d)), x, y), sum(diffs[p] for p in (a, b, c, d))


def _case(
    seed: int,
    *,
    sparse: bool = False,
    nested: bool = False,
    late: bool = False,
    count: int = 48,
) -> Case:
    """Order 276 distances on 24 Entities including ties.

    Give adjacent comparisons in score order or a random third of them.
    For ordinary batches alternate Entity queries with sandwich queries.
    For Collection batches compare two Entities from a four-member subject.
    Half choose members who individually agree or tie. Late cases append
    one irreducible balanced fact. Scores supply a witness for every query.
    """
    rng = Random(seed)
    ids = range(24)
    pairs = list(combinations(ids, 2))
    score = {pair: rng.randrange(512) for pair in pairs}
    rng.shuffle(pairs)
    pairs.sort(key=score.__getitem__)

    def sign(d: int) -> int:
        return (d > 0) - (d < 0)

    facts: list[Decision] = [
        (*_question(u, v), sign(score[u] - score[v])) for u, v in pairwise(pairs)
    ]
    rng.shuffle(facts)
    if sparse:
        facts = facts[: len(facts) // 3]
    if late:
        a, b, x, y = rng.sample(ids, 4)
        d = sum(score[_pair(p, x)] - score[_pair(p, y)] for p in (a, b))
        facts.append(((a, b), x, y, sign(d)))
    qs: list[Query] = []
    witnesses: list[frozenset[int]] = []
    for i in range(count):
        q, value = _query(rng, ids, score, i, nested=nested)
        qs.append(q)
        witnesses.append(frozenset({sign(value)}))
    return Case(facts, qs, witnesses, complete=not sparse and not nested)


def suites() -> dict[str, Suite]:
    """Compare a complete linear solver, on-demand matching and indexed cuts."""
    basic: dict[str, Setup] = {
        "Linear": lambda c: Linear(c.facts),
        "Search": lambda c: Disjoint(c.facts, closure=False),
        "Closure": lambda c: Disjoint(c.facts),
    }
    extra: dict[str, Setup] = {
        **basic,
        "Restart": lambda c: Disjoint(c.facts, retain=False),
    }
    return {
        "one": (lambda seed: _case(seed, count=1), basic),
        "dense": (_case, basic),
        "sparse": (lambda seed: _case(seed, sparse=True), basic),
        "nested": (lambda seed: _case(seed, nested=True), basic),
        "late_dense": (lambda seed: _case(seed, late=True), extra),
        "late_sparse": (lambda seed: _case(seed, late=True, sparse=True), extra),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31004)
