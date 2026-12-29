"""Check local graph conclusions against direct coordinate formulas."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]
# ruff: file-ignore[private-member-access]  # Shared synthetic cases use known drawings.
from __future__ import annotations

from random import Random
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms import cases, geometry
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.relations import Relations

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class LocalTests(TestCase):
    """Check strict and weak arcs in and across triples."""

    def test_path(self) -> None:
        """A weak local arc plus a strict arc to a fourth Entity is strict."""
        facts: list[Decision] = [(0, 1, (0, 2), 0), (1, 2, 3, -1)]
        for weak in (False, True):
            graph = Relations()
            for fact in facts:
                graph.decision(*fact)
            self.assertEqual(consequences(facts, graph, weak=weak), [(0, 1, 2, -1)])
            unknown = {-1, 0, 1}
            self.assertEqual(graph.comparison(1, 0, 2), {-1, 0} if weak else unknown)
            self.assertEqual(graph.comparison(1, 0, 3), {-1} if weak else unknown)
        for solve in (geometry.Euclidean, geometry.Hybrid):
            self.assertEqual(solve(facts).answer(1, 0, 3), {-1})

    def test_returning_weak_arc(self) -> None:
        """A weak path in the opposite direction forces a collinear triangle."""
        graph = Relations()
        graph.add((1, 2), (1, 0), strict=False)
        facts: list[Decision] = [(0, 1, (0, 2), 0)]
        forced = consequences(facts, graph)
        self.assertEqual(forced, [(0, 1, 2, -1), (1, 0, 2, 0), (2, 0, 1, 1)])
        self.assertEqual(graph.comparison(1, 0, 2), {0})
        self.assertEqual(consequences([*facts, *forced], graph), [])

    def test_multiple_weak_arcs(self) -> None:
        """A regular triangle and small perturbations realize all four branches."""
        graph = Relations()
        graph.add((1, 2), (0, 1), strict=False)
        graph.add((0, 1), (0, 2), strict=False)
        self.assertEqual(consequences([(0, 1, (0, 2), 1)], graph), [])
        self.assertEqual(graph.comparison(0, 1, 2), {-1, 0})
        self.assertEqual(graph.comparison(1, 0, 2), {0, 1})
        self.assertEqual(graph.comparison(2, 0, 1), {0, 1})

    def test_cancelled_support(self) -> None:
        """The common fourth member cancels. A given reversed answer is omitted."""
        facts: list[Decision] = [((0, 3), (3, 1), ((0, 2), 3), -1), (0, 2, 1, 1)]
        graph = Relations()
        self.assertEqual(consequences(facts, graph), [(1, 0, 2, -1)])
        self.assertEqual(graph.comparison(1, 0, 2), {-1})

    def test_random(self) -> None:
        """On isolated triples with unbalanced facts, every bound must be exact."""
        checked = 0
        for i in range(32):
            facts = cases._random_decisions(Random(i), [0, 1, 2], i % 6 + 1)
            if not any(
                sum(row.values()) and len({v for pair in row for v in pair}) == 3
                for p, x, y, _ in facts
                if (row := geometry._row(p, x, y))
            ):
                continue
            graph = Relations()
            for fact in facts:
                graph.decision(*fact)
            consequences(facts, graph)
            oracle = geometry.Euclidean(facts)
            for query in [(0, 1, 2), (1, 0, 2), (2, 0, 1)]:
                self.assertEqual(graph.comparison(*query), oracle.answer(*query))
                checked += 1
        self.assertGreaterEqual(checked, 60)
