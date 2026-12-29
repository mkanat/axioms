"""Test agreement with repeated, overlapping and nested alternatives."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import product, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.general_agreement import (
    General,
    Indexed,
    suites,
)
from ai.inference.experiments.algorithms.propagation.propagate import legal

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class GeneralAgreementTests(TestCase):
    """Cross-check all nine input signs in either direction against Linear."""

    def test_overlap(self) -> None:
        """Entity zero occurs in the subject and both alternatives."""
        for left, right in product((-1, 0, 1), repeat=2):
            for subject, target in [(0, (3, 0)), ((0, 3), 0)]:
                facts: list[Decision] = [
                    (subject, (0, 1), (2, 0), left),
                    (3, (0, 2), (1, 0), right),
                ]
                oracle = Linear(facts)
                for model in (General(facts), Indexed(facts)):
                    for a, b in [((2, 0), (1, 0)), ((1, 0), (2, 0))]:
                        self.assertEqual(
                            model.answer(target, a, b), oracle.answer(target, a, b)
                        )

    def test_opaque(self) -> None:
        """Skip an illegal member even when the full question has a proof."""
        model = Indexed([(2, 0, 1, -1)])
        self.assertEqual(model.answer(((0, 1), 2), 0, 1), {-1})
        self.assertEqual(model.answer(((0, 1), (2, 3)), (1, 0), (2, 3)), {0})
        self.assertEqual(model.hits, 0)

    def test_opaque_reuse(self) -> None:
        """The whole answer is still usable if a descendant is ineligible."""
        facts: list[Decision] = [(((0, 1), 2), 0, 1, 0), (3, 0, 1, -1)]
        model = Indexed(facts)
        self.assertEqual(model.answer((3, (2, (1, 0))), 1, 0), {1})
        self.assertEqual(model.hits, 1)

    def test_batches(self) -> None:
        """Verify Participation, full answer sets and expected shortcut coverage."""
        for name, (generate, _) in suites().items():
            case = generate(42)
            for p, x, y, _ in case.facts:
                self.assertTrue(legal(p, x, y))
            for q in case.questions:
                self.assertTrue(legal(*q))
            expected = sum(len(row) == 1 for row in case.reference)
            for solver in (
                General(case.facts),
                Indexed(case.facts),
                Agreement(case.facts),
            ):
                self.assertEqual(
                    list(starmap(solver.answer, case.questions)), case.reference
                )
                self.assertEqual(
                    solver.hits,
                    0
                    if isinstance(solver, Agreement) and name != "individual"
                    else expected,
                )
