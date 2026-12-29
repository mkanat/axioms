"""Time local triangle deductions with and without transmitting weak bounds.

Every trial asks one question on a connected record. Strict propagates only
singletons, Weak also propagates partial knowledge, and Pruned skips one
geometric test when a weak bound already excludes that preference. All three
fall back to Hybrid on an unrestricted graph result.
"""

# ruff: file-ignore[private-member-access]  # Share Hybrid's exact solver and deadline.
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiment.
from __future__ import annotations

from itertools import pairwise
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations.elimination import Elimination
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.relations import Relations

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def _two(
    target: geometry.Row,
    rows: list[geometry.Decision],
    bound: frozenset[int],
    deadline: float,
) -> frozenset[int]:
    """Resolve a bound containing a tie and one preference.

    If a tie works, Hybrid can test the remaining preference against just
    equalities. Otherwise consistency guarantees that preference.
    """
    ids, kept = geometry._connected(target, rows)
    drawing, query, linear = geometry._system(ids, kept, target)
    preference = next(iter(bound - {0}))
    if not geometry._possible(drawing, query, 0, deadline, linear=linear):
        return frozenset({preference})
    if any(s for _, s in kept):
        ids, ties = geometry._connected(target, [f for f in kept if f[1] == 0])
        drawing, query, linear = geometry._system(ids, ties, target)
    if geometry._possible(drawing, query, preference, deadline, linear=linear):
        return bound
    return frozenset({0})


class Local(geometry.Hybrid):
    """Run one local pass and path inference before exact tests."""

    def __init__(
        self,
        facts: list[Decision],
        *,
        weak: bool,
        prune: bool = False,
        timeout_ms: int = BUDGET_MS,
    ) -> None:
        """Charge graph construction to the same question budget as geometry."""
        super().__init__(facts, timeout_ms=timeout_ms)
        self.weak = weak
        self.prune = prune
        self.bound: frozenset[int] = frozenset()

    @override
    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Accept singleton graph bounds and test the remaining cases."""
        deadline = perf_counter() + self.timeout_ms / 1000
        graph = Relations()
        for fact in self.facts:
            graph.decision(*fact)
        consequences(self.facts, graph, weak=self.weak)
        self.bound = result = graph.comparison(subject, first, second)
        if len(result) > 1:
            target = geometry._row(subject, first, second)
            rows = [(geometry._row(p, x, y), v) for p, x, y, v in self.facts]
            if self.prune and len(result) == 2:
                result = _two(target, rows, result, deadline)
            else:
                result = self._infer(target, rows, deadline)
        geometry._remaining(deadline)
        return result


def _case(seed: int, kind: str) -> Case:
    """Relabel participants, reorder facts and reverse questions independently.

    For four Entities let M=(A,C). The first answer gives AB=AC/2,
    hence BA<=BC, except in strict where AB<AC/2 gives BA<BC.
    Usually BC=BD. In weak BC<BD instead, so BA<BD by a weak path.
    In open BC>BD. With A=0, B=1, C=-2 on a line and D above B,
    any BD in (0,3) works, giving every answer. With BC=BD use C=-2
    or C=2 and D above B to realize a strict answer or a tie. For
    strict choose C=3. In weak choose C=2 and BD=2.

    The hidden case adds DM<DB, excluding B=M and hence BA=BC.
    A=0, B=-1, C=2 and D=(1,sqrt(5)) work. The forced tie case
    instead ties D and (B,D) against M and B. The midpoint identity
    then gives BM²=0, so B=M. Both hidden cases initially
    have the same two-answer path bound as partial.

    In chain, four consecutive weak bounds BA[i]<=BA[i+1] precede
    one strict bound BA[4]<BD. Positions B=0, A[i]=3**i, D=3**5
    realize the five decisions on seven distinct Entities.
    """
    rng = Random(seed)
    size = 7 if kind == "chain" else 4
    b, d, *neighbors = rng.sample(range(size), size)
    a, c = neighbors[:2]
    facts: list[Decision] = [
        (x, b, (x, y), -1 if kind == "strict" else 0) for x, y in pairwise(neighbors)
    ]
    last = {"weak": -1, "chain": -1, "open": 1}.get(kind, 0)
    facts.append((b, neighbors[-1], d, last))
    if kind == "hidden":
        facts.append((d, (a, c), b, -1))
    if kind == "tie":
        facts.extend([(d, (a, c), b, 0), ((b, d), (a, c), b, 0)])
    expected = {"open": (-1, 0, 1), "partial": (-1, 0), "tie": (0,)}.get(kind, (-1,))
    rng.shuffle(facts)
    rows = [(p, y, x, -v) if rng.randrange(2) else (p, x, y, v) for p, x, y, v in facts]
    query: Query = (b, a, d)
    answer = frozenset(expected)
    if rng.randrange(2):
        query = (b, d, a)
        answer = frozenset(-s for s in expected)
    return Case(rows, [query], [answer], complete=True)


def suites() -> dict[str, Suite]:
    """Compare full geometry and bounded elimination with three local variants."""

    def suite(kind: str) -> Suite:
        return (
            lambda seed: _case(seed, kind),
            {
                "Hybrid": lambda c: geometry.Hybrid(c.facts, timeout_ms=BUDGET_MS),
                "Elimination": lambda c: Elimination(c.facts, timeout_ms=BUDGET_MS),
                "Strict": lambda c: Local(c.facts, weak=False),
                "Weak": lambda c: Local(c.facts, weak=True),
                "Pruned": lambda c: Local(c.facts, weak=True, prune=True),
            },
        )

    return {
        name: suite(name)
        for name in ("weak", "strict", "partial", "hidden", "tie", "open", "chain")
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31003)
