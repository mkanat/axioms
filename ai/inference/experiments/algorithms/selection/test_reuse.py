"""Ensure index reuse draws new questions without changing the decisions."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.selection.reuse import combine


def _sample(seed: int) -> Case:
    """Expose the generator's seed in a question for a deterministic check."""
    return Case(
        [(0, 1, 2, 0)], [(seed + 3, 1, 2)], [frozenset({-1, 0, 1})], complete=True
    )


class ReuseTests(TestCase):
    """Exercise the concatenation independently of solver and corpus."""

    def test_batches(self) -> None:
        """Generate multiple fresh cases, sharing only the record."""
        case = combine(_sample, 1351, 6)
        self.assertEqual(case, combine(_sample, 1351, 6))
        self.assertEqual(case.questions[:3], combine(_sample, 1351, 3).questions)
        self.assertEqual(len(set(case.questions)), 6)
        self.assertEqual(len(case.reference), 6)
        self.assertTrue(case.complete)
        self.assertEqual(case.facts, [(0, 1, 2, 0)])

    def test_changed_record(self) -> None:
        """Never use the first index with different evidence."""

        def changed(seed: int) -> Case:
            return Case([(seed + 3, 1, 2, 0)], [], [])

        with self.assertRaisesRegex(ValueError, "same record"):
            combine(changed, 1351, 2)
