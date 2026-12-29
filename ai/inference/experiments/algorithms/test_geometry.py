"""Check both geometry methods against exact outcomes from the papers."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Euclidean, Hybrid

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.geometry import Fact, Participant


class GeometryTests(TestCase):
    """Require the entire set of answers, including ties on boundaries."""

    def check_case(
        self,
        facts: list[Fact],
        query: tuple[Participant, Participant, Participant],
        expected: set[int],
    ) -> None:
        """Check both orientations and both methods."""
        p, a, b = query
        for method in (Euclidean, Hybrid):
            with self.subTest(method=method.__name__, query=query, facts=facts):
                model = method(facts)
                self.assertEqual(model.answer(p, a, b), expected)
                self.assertEqual(model.answer(p, b, a), {-x for x in expected})

    def test_midpoint(self) -> None:
        """Part III gives each possible result as A's answer changes."""
        for sign, expected in ((-1, {-1}), (0, {-1, 0}), (1, {-1, 0, 1})):
            self.check_case([(0, 1, (0, 2), sign)], (1, 0, 2), expected)
        self.check_case([(1, 0, 2, 0)], (0, 1, (0, 2)), {0, 1})

    def test_partial_knowledge(self) -> None:
        """A true strict preference need not remove the boundary drawing."""
        self.check_case([(0, 1, (0, 2), 0), (0, 1, 2, -1)], (1, 0, 2), {-1, 0})
        self.check_case([(0, 1, (0, 2), 0), (3, 4, 5, 0)], (1, 0, 2), {-1, 0})

    def test_coincident_marks(self) -> None:
        """A collinear triple makes every other judge tie B with (A,C)."""
        facts: list[Fact] = [(0, 1, (0, 2), 0), (1, 0, 2, 0)]
        self.check_case(facts, (3, 1, (0, 2)), {0})
        self.check_case(facts, ((3, 4), 1, (0, 2)), {0})

    def test_nested_collections(self) -> None:
        """Common midpoint operations can hide a smaller question."""
        self.check_case([], ((0, (1, 2)), 0, (1, 2)), {0})
        self.check_case([(0, 1, 2, -1)], (((0, 3), 4), ((1, 3), 4), ((2, 3), 4)), {-1})
        self.check_case([((0, 3), (1, 3), ((0, 2), 3), 0)], (1, 0, 2), {-1, 0})

    def test_balanced(self) -> None:
        """Reverse Agreement works through a balanced Collection decision."""
        self.check_case([(0, 1, 2, -1), ((0, 3), 1, 2, 0)], (3, 1, 2), {1})
        self.check_case([(0, 1, 2, -1)], ((0, 3), 1, 2), {-1, 0, 1})
        self.check_case([(0, 1, 2, 0), (3, 1, 2, 0)], ((0, 3), 1, 2), {0})

    def test_expired_budget(self) -> None:
        """Incomplete work must not be reported as an answer."""
        for method in (Euclidean, Hybrid):
            with self.assertRaises(TimeoutError):
                method([], timeout_ms=0).answer(0, 1, 2)
