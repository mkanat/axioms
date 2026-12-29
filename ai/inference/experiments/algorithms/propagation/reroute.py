"""Test label restarts on fresh connected cases with the same total deadline.

Run bounded linear elimination only once. If that fails, give Hybrid 40 ms
per attempt, starting with the original labels and then consistently permuting
them to change the solver's variable order. Every retry recomputes the full
answer set. Overshoots and wasted work count against the original 250 ms.
The four-Entity control uses Hybrid's usual Gram representation. Five Entities
use Hybrid's coordinates. Each trial asks one previously unseen question.
"""

# ruff: file-ignore[private-member-access,suspicious-non-cryptographic-random-usage]  # Same deadline, seeded permutations.
from __future__ import annotations

from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.combinations.elimination import (
    Elimination,
    project,
)
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.randomized import (
    Combined,
    generate,
)

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite
    from ai.inference.experiments.algorithms.geometry import Decision, Row


def _rename(row: Row, labels: dict[int, int]) -> Row:
    """Keep unordered pair keys canonical as the Entity labels change."""
    out: Row = {}
    for (a, b), v in row.items():
        x, y = labels[a], labels[b]
        out[(x, y) if x < y else (y, x)] = v
    return out


class Restart(Hybrid):
    """Apply one linear projection, then retry the complete geometric tests."""

    @staticmethod
    @override
    def _infer(target: Row, facts: list[Decision], deadline: float) -> frozenset[int]:
        ids, kept = geometry._connected(target, facts)
        answer = project(target, kept, deadline)
        if answer is not None:
            return answer
        row, rows = target, facts
        rng = Random(703)
        for _ in range(8):
            geometry._remaining(deadline)
            try:
                return Hybrid._infer(row, rows, min(perf_counter() + 0.040, deadline))
            except TimeoutError:
                geometry._remaining(deadline)
                labels = dict(zip(ids, rng.sample(ids, len(ids)), strict=True))
                row = _rename(target, labels)
                rows = [(_rename(r, labels), s) for r, s in kept]
        raise TimeoutError("Restart budget exhausted")


class CombinedRestart(Integrated):
    """Apply propagation first and use Restart on an unresolved question."""

    @override
    def _exact(self, q: Query, deadline: float) -> frozenset[int]:
        self.fallback_calls += 1
        rows = [(geometry._row(p, x, y), v) for p, x, y, v in self._original]
        return Restart._infer(geometry._row(*q), rows, deadline)  # pyrefly: ignore[protected-access]  # Reuse the original deadline.


def suites() -> dict[str, Suite]:
    """Use independent seeds with both original comparison distributions."""

    def trial(n: int, count: int) -> Suite:
        return (
            lambda seed: generate(seed, n, count),
            {
                "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
                "Elimination": lambda c: Elimination(c.facts, timeout_ms=BUDGET_MS),
                "Combined": lambda c: Combined(c.facts, timeout_ms=BUDGET_MS),
                "Restart": lambda c: Restart(c.facts, timeout_ms=BUDGET_MS),
                "CombinedRestart": lambda c: CombinedRestart(
                    c.facts, timeout_ms=BUDGET_MS
                ),
            },
        )

    return {"square": trial(4, 8), "five": trial(5, 6)}


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31107)
