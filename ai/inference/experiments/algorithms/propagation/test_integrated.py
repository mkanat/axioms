"""Integration checks for reuse, bounded feedback, and exact fallback."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import permutations
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.integrated import Integrated

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query

A, B, C, D, E, F = range(6)


class IntegratedTests(TestCase):
    """Exercise the interface used in the benchmark, including repeated questions."""

    def test_deadline(self) -> None:
        """A missed deadline is never returned as a sign or full freedom."""
        cases: list[list[Decision]] = [[], [(A, B, C, -1)]]
        for facts in cases:
            with self.assertRaises(TimeoutError):
                Integrated(facts, timeout_ms=0).answer(A, B, C)

    def test_graph_completeness(self) -> None:
        """Missing paths decide ordinary questions only on pure Entity records."""
        model = Integrated([(A, B, C, -1)])
        self.assertEqual(model.answer(D, B, C), {-1, 0, 1})
        self.assertEqual(model.fallback_calls, 0)
        weak = Integrated([(A, B, (A, C), 0)])
        self.assertEqual(weak.answer(B, C, A), {0, 1})
        self.assertEqual(weak.fallback_calls, 1)

    def test_two_rounds(self) -> None:
        """One pass derives a new tie. The second turns it into a weak bound."""
        facts: list[Decision] = [
            (E, (A, D), (E, (A, D)), 0),
            (E, B, (A, C), 0),
            (D, B, (A, C), 0),
            (B, C, D, -1),
        ]
        original = facts.copy()
        model = Integrated(facts)
        self.assertEqual(model.answer(B, A, D), {-1})
        self.assertEqual(model.rounds, 2)
        self.assertEqual(model.answer(B, D, A), {1})
        self.assertEqual(model.rounds, 2)
        self.assertEqual(model.fallback_calls, 0)
        self.assertEqual(facts, original)

    def test_order_independence(self) -> None:
        """Alternate agreement, unresolved balanced queries and their reverse."""
        facts: list[Decision] = [((A, B), C, D, 0), (A, D, C, -1), (E, C, D, -1)]
        queries: list[Query] = [
            ((B, E), D, C),
            ((A, E), C, D),
            (B, D, C),
            ((B, F), D, C),
        ]
        oracle = Linear(facts)
        expected = {q: oracle.answer(*q) for q in queries}
        for order in permutations(queries):
            model = Integrated(facts)
            for p, x, y in order:
                result = model.answer(p, x, y)
                self.assertEqual(result, expected[(p, x, y)])
                self.assertEqual(model.answer(p, y, x), {-v for v in result})

    def test_empty_and_mixed_fallback(self) -> None:
        """A static record may require both forms of fallback in one batch."""
        model = Integrated([])
        for _ in range(2):
            self.assertEqual(model.answer(B, (A, C), (B, (A, C))), {0, 1})
            self.assertEqual(model.answer((A, B), C, D), {-1, 0, 1})
        self.assertEqual(model.fallback_calls, 4)
