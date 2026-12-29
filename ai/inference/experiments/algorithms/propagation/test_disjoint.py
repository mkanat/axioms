"""Check reduction to true distance orders and exact fallback on residual sums."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.disjoint import Disjoint

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query


class DisjointTests(TestCase):
    """Exercise both indexes through legal Entity and Collection questions."""

    def test_crossing_chain(self) -> None:
        """AB compares with CD by a sandwich, and CD with AC at C."""
        for u, v in product((-1, 0, 1), repeat=2):
            facts: list[Decision] = [((0, 2), (1, 2), (0, 3), u), (2, 3, 0, v)]
            expected = {-1, 0, 1} if u * v < 0 else {u or v}
            for closure in (False, True):
                m = Disjoint(facts, closure=closure)
                self.assertEqual(m.answer(0, 1, 2), expected)
                self.assertEqual(m.answer((2, 0), (3, 0), (2, 1)), {-u})
                self.assertEqual(m.answer(0, 1, 4), {-1, 0, 1})
                self.assertIsNone(m.linear)

    def test_crossing_match(self) -> None:
        """Each individual term has only a match associated with the other member."""
        # AC < BD, BC = AD forces (A,B) to favor C over D even
        # without any judgment about C vs D at A or B.
        facts: list[Decision] = [
            ((0, 1), (2, 1), (0, 3), -1),
            ((1, 0), (2, 0), (1, 3), 0),
        ]
        for closure in (False, True):
            model = Disjoint(facts, closure=closure)
            self.assertEqual(model.answer((0, 1), 2, 3), {-1})
            self.assertEqual(model.answer(0, 2, 3), {-1, 0, 1})
            self.assertEqual(model.answer(1, 2, 3), {-1, 0, 1})
            self.assertIsNone(model.linear)

    def test_residual(self) -> None:
        """A graph miss needs all remaining evidence, a forced answer can bypass it."""
        facts: list[Decision] = [
            ((0, 2), (1, 2), (0, 3), -1),
            (2, 3, 0, -1),
            ((0, 4), 1, 2, 0),
        ]
        for closure in (False, True):
            model = Disjoint(facts, closure=closure)
            self.assertEqual(model.answer(0, 1, 2), {-1})
            self.assertIsNone(model.linear)
            self.assertEqual(model.answer(4, 1, 2), {1})
            self.assertIsNotNone(model.linear)

    def test_triangle_nonorders(self) -> None:
        """Unequal factors can invalidate pair-order paths."""
        with self.assertRaises(ValueError):
            Disjoint([(0, 1, (0, 2), 0)])

    def test_mixed_orders(self) -> None:
        """Exhaust all 27 sign patterns on a chain of disjoint comparisons."""
        questions: list[Query] = [
            ((0, 2), (1, 2), (0, 3)),
            ((2, 4), (3, 4), (2, 5)),
            ((4, 0), (5, 0), (4, 2)),
        ]
        for signs in product((-1, 0, 1), repeat=3):
            facts: list[Decision] = [
                (*q, s) for q, s in zip(questions, signs, strict=True)
            ]
            oracle = Linear(facts)
            for q in [(0, 1, 2), ((0, 4), (1, 4), (0, 5)), ((0, 5), 1, 2)]:
                expected = oracle.answer(*q)
                for closure in (False, True):
                    self.assertEqual(
                        Disjoint(facts, closure=closure).answer(*q), expected
                    )
