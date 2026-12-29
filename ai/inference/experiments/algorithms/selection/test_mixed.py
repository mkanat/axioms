"""Check the mixed selector's domain guards and per-question policies."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion,private-member-access]  # Compare the internal row normalizations.
from __future__ import annotations

from itertools import permutations, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.propagation import (
    crossover,
    feedback,
    general_agreement,
)
from ai.inference.experiments.algorithms.selection import mixed

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point


class MixedTests(TestCase):
    """Check exact sets, including misses and questions with two answers."""

    def test_normalization(self) -> None:
        """Fast integer expansion must agree with rational expansion in both orientations."""
        points: list[Point] = [0, 1, -3, (0, 1), (-3, (0, 1)), ((0, -3), (1, -3))]
        for q in permutations(points, 3):
            self.assertEqual(mixed._row(*q), geometry._row(*q), q)

    def test_agreement(self) -> None:
        """Adaptive uses both individual and Collection indexes without accepting a miss."""
        for case in (
            crossover.generate(45, 12),
            general_agreement.generate(
                46, hits=12, reverse=True, regrouped=True, overlap=False
            ),
        ):
            model = mixed.Mixed(case.facts, len(case.questions), adaptive=True)
            for q, expected in zip(case.questions, case.reference, strict=True):
                self.assertEqual(model.answer(*q), expected)
                self.assertEqual(
                    model.route, "Agreement" if len(expected) == 1 else "Linear"
                )

    def test_switch_to_unbalanced(self) -> None:
        """The first balanced batch must never let a later unbalanced query use Linear."""
        case = crossover.generate(390, 24)
        model = mixed.Mixed(case.facts, 25, adaptive=True)
        self.assertEqual(list(starmap(model.answer, case.questions)), case.reference)
        self.assertEqual(model.answer(101, 102, (101, 103)), {-1, 0, 1})
        self.assertEqual(model.route, "Triangle")

    def test_switch_to_rules(self) -> None:
        """Overlapping Collection ties can turn a slow geometry call into a proof."""
        case = feedback.mixed(42, nested=True)
        model = mixed.Mixed(case.facts, 1, adaptive=True)
        self.assertEqual(model.answer(*case.questions[0]), case.reference[0])
        self.assertEqual(model.route, "Rules")

    def test_alias_does_not_enlarge_answer(self) -> None:
        """Following substitution, distinctness still excludes a tie."""
        facts: list[Decision] = [(1, (0, 2), (1, (0, 2)), 0)]
        model = mixed.Mixed(facts, 1, rules=True)
        self.assertEqual(model.answer(3, (0, 2), (3, (0, 2))), {1})

    def test_normalized_hit(self) -> None:
        """Cancellations and reversed questions need no fallback."""
        facts: list[Decision] = [((0, 7), (1, 7), ((0, 2), 7), -1)]
        for count in (1, 2):
            model = mixed.Mixed(facts, count)
            self.assertEqual(model.answer(0, (0, 2), 1), {1})
            self.assertEqual(model.route, "Recorded")

    def test_budget(self) -> None:
        """Even an immediate answer must respect the budget."""
        with self.assertRaises(TimeoutError):
            mixed.Mixed([], 1, timeout_ms=0).answer(0, 1, 2)

    def test_size_guard(self) -> None:
        """An oversized nonlinear component returns no answer."""
        facts: list[Decision] = [(0, i, i + 1, -1) for i in range(1, 129)]
        with self.assertRaisesRegex(TimeoutError, "Component too large"):
            mixed.Mixed(facts, 1).answer(0, 1, (0, 128))
