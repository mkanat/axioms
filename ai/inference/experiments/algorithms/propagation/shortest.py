"""Return a minimum number of original Entity decisions explaining a forced answer.

Use the same breadth-first principle as tools/audit/audit.py. Here the graph
accepts consistent integer-coded records, and we compare search alone with
pruning by a precomputed reachability table. Ties cost one decision per edge
even when the table puts the whole tie class in a single vertex.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiments.
from __future__ import annotations

from collections import deque
from itertools import pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast, override

from ai.inference.experiments.algorithms.cases import Case, ordered
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Model, Setup, Suite
    from ai.inference.experiments.algorithms.cases import Row
    from ai.inference.experiments.algorithms.chains import Pair

_ALL = frozenset({-1, 0, 1})


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a < b else (b, a)


def _trace(parent: dict[Pair, tuple[Pair, int]], v: Pair) -> list[int]:
    """Trace from one end of a search branch back to its root."""
    result: list[int] = []
    while parent[v][1] != -1:
        v, index = parent[v]
        result.append(index)
    return result


class Shortest:
    """Find a shortest chain in the original, uncontracted graph."""

    def __init__(self, facts: list[Row], *, guided: bool = False) -> None:
        """Retain the original zero-based index on each directed edge."""
        self._facts = facts
        self._closure = Closure(facts) if guided else None
        self._edges: dict[Pair, list[tuple[Pair, int]]] = {}
        for i, (p, a, b, v) in enumerate(facts):
            x, y = _pair(p, a), _pair(p, b)
            if v <= 0:
                self._edges.setdefault(x, []).append((y, i))
            if v >= 0:
                self._edges.setdefault(y, []).append((x, i))

    def _path(self, start: Pair, goal: Pair) -> list[int]:
        parent = {start: (start, -1)}
        queue = deque([start])
        while queue:
            v = queue.popleft()
            for w, i in self._edges.get(v, ()):
                if w in parent:
                    continue
                if w == goal:
                    return [*reversed(_trace(parent, v)), i]
                if self._closure is None or self._closure.reachable(w, goal):
                    parent[w] = (v, i)
                    queue.append(w)
        return []

    def explain(self, p: int, a: int, b: int) -> tuple[frozenset[int], list[int]]:
        """Return allowed answers and a shortest proof ordered from shorter to longer.

        The record may contain the question itself, which would be a one-step
        explanation. Leave it out of the input to seek an independent deduction.
        An open question returns all three answers and no proof.
        """
        x, y = _pair(p, a), _pair(p, b)
        if self._closure is not None:
            allowed = self._closure.answer(p, a, b)
            if len(allowed) > 1:
                return allowed, []
            if 1 in allowed:
                x, y = y, x
            return allowed, self._path(x, y)
        for start, goal, sign in ((x, y, -1), (y, x, 1)):
            path = self._path(start, goal)
            if path:
                strict = any(self._facts[i][3] for i in path)
                return frozenset({sign if strict else 0}), path
        return _ALL, []

    def answer(self, p: int, a: int, b: int) -> frozenset[int]:
        """Charge the entire cost of materializing the proof to the timed call."""
        return self.explain(p, a, b)[0]


class Meet(Shortest):
    """Use Closure to choose direction, then search from both ends."""

    def __init__(self, facts: list[Row]) -> None:
        """Index incoming edges for the backward half of the search."""
        super().__init__(facts, guided=True)
        self._incoming: dict[Pair, list[tuple[Pair, int]]] = {}
        for v, steps in self._edges.items():
            for w, i in steps:
                self._incoming.setdefault(w, []).append((v, i))

    @override
    def _path(self, start: Pair, goal: Pair) -> list[int]:
        # Each completed layer increases the shortest possible length of
        # any unseen connection by one. The first intersection is optimal.
        frontiers = [[start], [goal]]
        parents = [{start: (start, -1)}, {goal: (goal, -1)}]
        while frontiers[0] and frontiers[1]:
            side = int(len(frontiers[0]) > len(frontiers[1]))
            edges = self._incoming if side else self._edges
            visited, other = parents[side], parents[1 - side]
            pending: list[Pair] = []
            for v in frontiers[side]:
                for w, i in edges.get(v, ()):
                    if w in visited:
                        continue
                    visited[w] = (v, i)
                    if w in other:
                        return [
                            *reversed(_trace(parents[0], w)),
                            *_trace(parents[1], w),
                        ]
                    pending.append(w)
            frontiers[side] = pending
        raise ValueError("Closure predicted a proof but no path exists")


def sparse(seed: int) -> Case:
    """Retain a random third of the 96-Entity decisions and ask 128 questions.

    Each original answer is a witness. Removing decisions can allow new answers.
    """
    case = ordered(seed, count=128)
    case.facts = case.facts[: len(case.facts) // 3]
    case.complete = False
    return case


def chains(seed: int) -> Case:
    """Sixteen separate 255-edge chains sharing a subject, 16 forced questions of each kind and 16 open.

    Within a chain compare one of its first 64 vertices to one of its last
    64. Each chain has either all strict preferences or all ties. Open
    questions compare vertices from separate chains. No two chains have
    a graph vertex in common, so we can shift each set of scores freely.
    """
    rng = Random(seed)
    labels = rng.sample(range(1, 4097), 4096)
    groups = [labels[i : i + 256] for i in range(0, 4096, 256)]
    case = Case([], [], [], complete=True)
    for i, group in enumerate(groups):
        sign = -(i % 2)
        for a, b in pairwise(group):
            case.facts.append((0, a, b, sign))
        for _ in range(2):
            x, y = rng.choice(group[:64]), rng.choice(group[-64:])
            reverse = rng.randrange(2)
            case.questions.append((0, y, x) if reverse else (0, x, y))
            case.reference.append(frozenset({-sign if reverse else sign}))
        case.questions.append((0, rng.choice(group), rng.choice(groups[i - 1])))
        case.reference.append(_ALL)
    rng.shuffle(case.facts)
    return case


def suites() -> dict[str, Suite]:
    """Compare two answer-only baselines and three shortest-explanation methods."""
    methods: dict[str, Setup] = {
        "Search": lambda c: cast("Model", Search(cast("list[Row]", c.facts))),
        "Closure": lambda c: cast("Model", Closure(cast("list[Row]", c.facts))),
        "Shortest": lambda c: cast("Model", Shortest(cast("list[Row]", c.facts))),
        "Guided": lambda c: cast(
            "Model", Shortest(cast("list[Row]", c.facts), guided=True)
        ),
        "Meet": lambda c: cast("Model", Meet(cast("list[Row]", c.facts))),
    }
    return {
        "one": (lambda seed: ordered(seed, count=1), methods),
        "batch": (lambda seed: ordered(seed, count=128), methods),
        "sparse": (sparse, methods),
        "chains": (chains, methods),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31011)
