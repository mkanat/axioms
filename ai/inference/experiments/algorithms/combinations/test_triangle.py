"""Check full triangle answers against direct coordinates and boundary cases."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]
from __future__ import annotations

from random import Random
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms import cases, geometry
from ai.inference.experiments.algorithms.combinations.triangle import Triangle

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query


class TriangleTests(TestCase):
    """Test equalities, strict preferences, and degenerate triangles."""

    def check_case(
        self, facts: list[Decision], query: Query, expected: set[int]
    ) -> None:
        """Test the direct and triangle methods in both orientations."""
        p, x, y = query
        for method in (Triangle, geometry.Euclidean):
            solver = method(facts)
            self.assertEqual(solver.answer(p, x, y), expected)
            self.assertEqual(solver.answer(p, y, x), {-s for s in expected})

    def test_endpoint(self) -> None:
        """Allow collinear ties, excluding endpoints removed by strict inequalities."""
        q: Query = (0, 1, (0, 2))
        self.check_case([(1, 0, 2, 0)], q, {0, 1})
        self.check_case([(1, 0, 2, 1)], q, {1})
        self.check_case([(1, 0, 2, -1)], q, {-1, 0, 1})
        self.check_case([(*q, 0)], (1, 0, 2), {-1, 0})
        self.check_case([(*q, 0), (1, 0, 2, 0)], (2, 1, 0), {-1})

    def test_tangency(self) -> None:
        """A midpoint can coincide with an Entity, but two Entities cannot."""
        self.check_case([], (1, (0, 2), (1, (0, 2))), {0, 1})
        self.check_case([(1, 0, 2, 1)], (1, (0, 2), (1, (0, 2))), {1})
        self.check_case([], ((0, (1, 2)), 0, (1, 2)), {0})

    def test_open_halfplanes(self) -> None:
        """Cover duplicate strict rows, including boundaries through the center."""
        facts: list[Decision] = [(0, 1, 2, -1), (2, 0, 1, -1)]
        self.check_case(facts, (1, 0, 2), {-1})
        self.check_case(facts, (2, 0, 1), {-1})
        self.check_case([(0, 1, (0, 2), -1)], (1, 0, 2), {-1})

    def test_random(self) -> None:
        """Compare the complete sets on independently generated combinations."""
        for i in range(12):
            rows = cases._random_decisions(Random(i), [0, 1, 2], 10)  # ruff: ignore[private-member-access]
            facts = rows[: i % 6]
            solver = Triangle(facts)
            oracle = geometry.Euclidean(facts)
            for p, x, y, _ in rows[6:]:
                self.assertEqual(solver.answer(p, x, y), oracle.answer(p, x, y))
