"""Exercise shortcuts together with exact fallback."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import product, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.combinations.composed import (
    Simplified,
    wrapped,
)
from ai.inference.experiments.algorithms.combinations.word_pairs import Pairs
from ai.inference.experiments.algorithms.ideals import Ideals

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row


class CombinationsTests(TestCase):
    """Include mixed hits and misses, ties, and paths crossing between members."""

    def test_wrapped(self) -> None:
        """Undo separate common members before using both directions of Agreement."""
        case = wrapped(13, 24)
        model = Simplified(case.facts, propagate=True)
        self.assertEqual(list(starmap(model.answer, case.questions)), case.reference)

    def test_pairs(self) -> None:
        """Use four distinct Entities with all 81 assignments of the four scores."""
        for scores in product(range(3), repeat=4):
            facts: list[Row] = []
            for i, (p, a, b) in enumerate(((0, 2, 3), (3, 0, 1), (1, 3, 2), (2, 1, 0))):
                x, y = scores[i], scores[(i + 1) % 4]
                facts.append((p, a, b, (x > y) - (x < y)))
            for subset in (facts, facts[1:], facts[1:3], facts[:1], facts[:0]):
                expected = Ideals(Closure(subset)).answer((0, 1), 2, 3)
                for cross, closure in product((True, False), repeat=2):
                    model = Pairs(subset, cross=cross, closure=closure)
                    self.assertEqual(model.answer((0, 1), 2, 3), expected)

    def test_augment(self) -> None:
        """The paper's two cross-subject paths force a preference despite disagreement."""
        facts: list[Row] = [
            (0, 2, 3, -1),
            (1, 2, 3, 1),
            (2, 0, 3, -1),
            (3, 2, 1, -1),
            (1, 2, 0, -1),
            (0, 1, 3, -1),
        ]
        self.assertEqual(Pairs(facts, cross=True).answer((0, 1), 2, 3), {-1})
