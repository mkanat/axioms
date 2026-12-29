"""Check the elementary statistics against small exact counts."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms.analyze import Timing, interval, sign_test


class AnalysisTests(TestCase):
    """Exercise ties, interval indexing and deadline costs."""

    def test_sign_test(self) -> None:
        """Count all extreme outcomes in either tail."""
        self.assertEqual(sign_test(0, 0), 1)
        self.assertEqual(sign_test(4, 4), 1)
        self.assertEqual(sign_test(1, 7), 18 / 256)
        self.assertEqual(sign_test(17, 0), 2 / 2**17)

    def test_interval(self) -> None:
        """Six draws put the median between the extremes with probability 62/64."""
        sample = [3.0, 5.0, 1.0, 2.0, 4.0, 6.0]
        self.assertEqual(interval(sample, 1), (1.0, 6.0))
        self.assertEqual(interval(sample, 2), (0.0, float("inf")))
        self.assertEqual(interval([float(i) for i in range(1, 49)], 14), (14.0, 35.0))

    def test_deadline(self) -> None:
        """Account for solver overshoot and avoid capping unbudgeted methods."""
        self.assertEqual(Timing(1, 1, 270, missed=True, counts=(0, 0, 0)).total, 250)
        self.assertEqual(Timing(1, 1, 270, missed=False, counts=(2, 0, 0)).total, 271)
