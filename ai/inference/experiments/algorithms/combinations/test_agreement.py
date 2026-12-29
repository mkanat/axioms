"""Check both directions of Agreement, including cases that need Linear."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import product, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.agreement import (
    Agreement,
    generate,
)
from ai.inference.experiments.algorithms.linear import Linear

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class AgreementTests(TestCase):
    """Compare the two rules against exact linear feasibility."""

    def test_signs(self) -> None:
        """Exercise all nine known sign pairs for either direction."""
        for x, y in product((-1, 0, 1), repeat=2):
            for first, second, target in [(2, 3, (2, 3)), ((2, 3), 3, 2)]:
                facts: list[Decision] = [(first, 0, 1, x), (second, 1, 0, y)]
                model = Agreement(facts)
                oracle = Linear(facts)
                self.assertEqual(
                    model.answer(target, 1, 0), oracle.answer(target, 1, 0)
                )
                self.assertEqual(
                    model.answer(target, 0, 1), oracle.answer(target, 0, 1)
                )

    def test_cycle(self) -> None:
        """Reverse queries with no starting sign must fall back safely."""
        facts: list[Decision] = [
            ((2, 3), 0, 1, 0),
            ((3, 4), 0, 1, 0),
            ((4, 2), 0, 1, 0),
        ]
        model = Agreement(facts)
        self.assertEqual(model.answer(2, 0, 1), {0})
        self.assertEqual(model.hits, 0)

    def test_overlap(self) -> None:
        """Leave shared-alternative subjects to the solver."""
        model = Agreement([])
        self.assertEqual(model.answer(((0, 1), 2), 0, 1), {-1, 0, 1})
        self.assertEqual(model.hits, 0)

    def test_controlled_batches(self) -> None:
        """Verify the complete reference sets and shortcut coverage."""
        for hits, direct in [(48, True), (48, False), (24, False), (0, False)]:
            case = generate(1202, hits=hits, direct=direct)
            both = Agreement(case.facts)
            forward = Agreement(case.facts, reverse=False)
            for model in (forward, both, Linear(case.facts)):
                self.assertEqual(
                    list(starmap(model.answer, case.questions)), case.reference
                )
            self.assertEqual(forward.hits, hits if direct else 0)
            self.assertEqual(both.hits, hits)
