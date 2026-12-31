# ruff: file-ignore[pytest-unittest-assertion]
"""Check the expectation by explicit enumeration of unrelated article pairs."""

from __future__ import annotations

import unittest
from collections import defaultdict

from ai.training.simple.align import coincidence


class TestCounts(unittest.TestCase):
    """Compare unordered and signed positions under an exact count control."""

    def test_expectation(self) -> None:
        """Recompute every unrelated comparison on fixed first occurrences."""
        left = [(1, 0, 2), (1, 2), (0, 0, 2, 1), (1, 2, 3), (3, 2, 1), (3,)]
        right = [(6, 0, 7), (7, 8), (7, 6), (6, 7, 8), (6, 8, 7), (7,)]
        en = [coincidence.evidence(r, {1: 1, 2: 2, 3: 3}, ordinary=True) for r in left]
        simple = [
            coincidence.evidence(r, {6: 1, 7: 2, 8: 3}, ordinary=False) for r in right
        ]
        cells: coincidence.Bins = defaultdict(coincidence.Cell)
        for a, b in zip(en, simple, strict=True):
            coincidence.assign(cells, "same", a, b)
        transfer = coincidence.accumulate(cells)
        for rule in coincidence.RULES:
            expected = 0.0
            actual = 0
            for i in range(5):
                rivals = [j for j in range(5) if i != j and ((i < 3) == (j < 3))]
                expected += sum(
                    len(simple[i][rule] & en[j][rule]) for j in rivals
                ) / len(rivals)
                actual += len(simple[i][rule] & en[i][rule])
            result = transfer[("same", "counts", rule)]
            self.assertEqual(result.singleton, 1)
            self.assertEqual(result.observations, actual)
            self.assertAlmostEqual(result.expected, expected)
            self.assertAlmostEqual(result.excess, actual - expected)
        sample = transfer[("same", "cohort", "word")]
        self.assertEqual(sample.singleton, 0)
        self.assertAlmostEqual(
            sample.expected,
            sum(len(a["word"] & b["word"]) for a in en for b in simple) / 5
            - sample.observations / 5,
        )
