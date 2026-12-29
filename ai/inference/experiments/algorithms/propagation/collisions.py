"""Try the boundary of a weak path and reject it if distinct marks must coincide.

Given L <= R, a proposed tie sets every intervening distance equal. Use
those equations to find midpoints, then eliminate again on position vectors.
Two distinct Entities forced to the same position rule out the tie. So do
coincident alternatives of a recorded strict preference. A failed check
only means the original problem still needs an exact solver.
"""

# ruff: file-ignore[private-member-access]  # Share baseline drawing tests and workloads.
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded trials.
from __future__ import annotations

from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations import marks
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.propagation import weakbench
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.relations import Relations

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point
    from ai.inference.experiments.algorithms.combinations.runner import Suite
    from ai.inference.experiments.algorithms.geometry import Pair, Row

type Basis = dict[Pair, Row]


def _insert(row: Row, basis: Basis) -> None:
    if rest := marks._reduce(row, basis):
        basis[min(rest)] = rest


def collision(
    left: Pair,
    right: Pair,
    graph: Relations,
    rows: list[geometry.Decision],
    facts: list[Decision],
) -> bool:
    """Given a proved left <= right, look for a contradiction under equality."""
    distances: Basis = {}
    triples: set[tuple[int, int, int]] = set()
    ids = set(left + right)
    for row, sign in rows:
        if not sign:
            _insert(row, distances)
            support = {i for pair in row for i in pair}
            ids.update(support)
            if len(support) == 3 and sum(row.values()):
                a, b, c = sorted(support)
                triples.add((a, b, c))
    _insert({left: 1, right: -1}, distances)
    for pair in combinations(sorted(ids), 2):
        if (
            pair != left
            and 1 not in graph.allowed(left, pair)
            and 1 not in graph.allowed(pair, right)
        ):
            _insert({left: 1, pair: -1}, distances)

    for _, x, y, sign in facts:
        if sign and not marks._reduce(geometry._row(x, y, x), distances):
            return True

    # Separate vector basis. Here key (i,i) denotes the position of i.
    positions: Basis = {}
    for a, b, c in sorted(triples):
        for m, x, y in ((a, b, c), (b, a, c), (c, a, b)):
            if not marks._reduce(geometry._row(m, (x, y), m), distances):
                _insert({(m, m): 2, (x, x): -1, (y, y): -1}, positions)
    return bool(positions) and any(
        not marks._reduce({(x, x): 1, (y, y): -1}, positions)
        for x, y in combinations(sorted(ids), 2)
    )


class Collision(geometry.Hybrid):
    """Add the collision test to the Pruned baseline, retaining its fallback."""

    @override
    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Use the shortcut only for two remaining signs and a pair order."""
        deadline = perf_counter() + self.timeout_ms / 1000
        graph = Relations()
        for fact in self.facts:
            graph.decision(*fact)
        consequences(self.facts, graph)
        result = graph.comparison(subject, first, second)
        if len(result) > 1:
            target = geometry._row(subject, first, second)
            rows = [(geometry._row(p, x, y), v) for p, x, y, v in self.facts]
            if len(result) == 2 and len(target) == 2 and not sum(target.values()):
                left, right = sorted(
                    target, key=target.__getitem__, reverse=-1 in result
                )
                if collision(left, right, graph, rows, self.facts):
                    result -= {0}
                else:
                    result = weakbench._two(target, rows, result, deadline)
            else:
                result = self._infer(target, rows, deadline)
        geometry._remaining(deadline)
        return result


def _chain(seed: int, size: int) -> Case:
    """Successive X tie B and (X,Y), giving BX <= BY along the whole chain.

    B=0 and neighbors at successive powers of 3 satisfy every premise.
    Equality between first and last would put every adjacent pair opposite
    each other about B. The third neighbor would coincide with the first.
    Randomize labels, premise order, alternative order and midpoint order.
    """
    rng = Random(seed)
    b, *neighbors = rng.sample(range(size), size)
    facts: list[Decision] = []
    for x, y in pairwise(neighbors):
        m = (x, y) if rng.randrange(2) else (y, x)
        facts.append((x, b, m, 0) if rng.randrange(2) else (x, m, b, 0))
    rng.shuffle(facts)
    a, d = neighbors[0], neighbors[-1]
    sign = -1
    if rng.randrange(2):
        a, d, sign = d, a, 1
    return Case(facts, [(b, a, d)], [frozenset({sign})], complete=True)


def suites() -> dict[str, Suite]:
    """Reuse four weakbench families as controls and add two weak chains."""

    def suite(kind: str) -> Suite:
        def generate(seed: int) -> Case:
            if kind in {"double", "chain"}:
                return _chain(seed, 4 if kind == "double" else 7)
            return weakbench._case(seed, kind)

        return generate, {
            "Hybrid": lambda c: geometry.Hybrid(c.facts, timeout_ms=BUDGET_MS),
            "Pruned": lambda c: weakbench.Local(c.facts, weak=True, prune=True),
            "Collision": lambda c: Collision(c.facts, timeout_ms=BUDGET_MS),
        }

    return {
        name: suite(name)
        for name in ("double", "chain", "hidden", "weak", "partial", "tie")
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31013)
