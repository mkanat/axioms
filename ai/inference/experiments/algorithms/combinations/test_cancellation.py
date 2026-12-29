"""Check cancellation, balance and fallback with partial and complete records."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import permutations, product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.cancellation import (
    Cancellation,
    strip_context,
)
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class CancellationTests(TestCase):
    """Check cases in which a graph is or isn't sufficient."""

    def test_nested(self) -> None:
        """Respect all three placements of the shared member, at every level."""
        self.assertEqual(
            strip_context((5, (0, 4)), ((4, 1), 5), (5, (2, 4))), (0, 1, 2)
        )
        self.assertEqual(strip_context((0, 4), (4, 1), 2), ((0, 4), (4, 1), 2))

    def test_regrouped(self) -> None:
        """Compare every individual question on four Entities after two decisions."""
        for s, t in product((-1, 0, 1), repeat=2):
            facts: list[Decision] = [
                (((0, 4), (5, 6)), ((4, 5), (1, 6)), ((6, 4), (5, 2)), s),
                ((2, 4), (0, 4), (4, 3), t),
            ]
            fast = Cancellation(facts)
            self.assertTrue(isinstance(fast.model, Ideals))
            reference = Linear(facts)
            for q in permutations(range(4), 3):
                self.assertEqual(fast.answer(*q), reference.answer(*q))

    def test_fallback(self) -> None:
        """Retain a non-reducible equality that forces the reverse member answer."""
        facts: list[Decision] = [((0, 5), (1, 5), (5, 2), -1), ((0, 3), 1, 2, 0)]
        for retain in (False, True):
            model = Cancellation(facts, retain=retain)
            self.assertTrue(isinstance(model.model, Linear))
            self.assertEqual(model.answer(3, 1, 2), {1})
            self.assertEqual(model.answer(4, 1, 2), {-1, 0, 1})

    def test_different_scales(self) -> None:
        """A common member in only two places does not imply common scale."""
        with self.assertRaises(ValueError):
            Cancellation([(0, (0, 1), 2, -1)])
        with self.assertRaises(ValueError):
            Cancellation([(0, 1, 2, -1)]).answer(0, (0, 1), 2)
