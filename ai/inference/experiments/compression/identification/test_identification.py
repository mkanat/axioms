"""Exercise complete token Similarity sheets and every subset of observed pairs."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.compression.identification.verify import orderings, verify


class IdentificationTests(TestCase):
    """Check both ordinal and numerical identification."""

    def test_orderings(self) -> None:
        """Recover the paper's totals and the multiplicity of each sheet."""
        counts = orderings()
        self.assertEqual(counts, {1: 2559, 3: 546, 9: 36, 27: 6})
        self.assertEqual(sum(counts.values()), 3147)
        self.assertEqual(sum(k * v for k, v in counts.items()), 4683)

    def test_counts(self) -> None:
        """Check assignment, judgment sheet and observation counts."""
        self.assertEqual(verify(3, 3), (27, 13, 6, 216))
        self.assertEqual(verify(4, 1), (1, 1, 1, 64))
        self.assertEqual(verify(4, 4), (4096, 1899, 1308, 262_144))
        self.assertEqual(verify(4, 6), (46_656, 3147, 240, 2_985_984))

    def test_scope(self) -> None:
        """Reject missing levels and insufficient tokens."""
        with self.assertRaises(ValueError):
            verify(2, 2)
        with self.assertRaises(ValueError):
            verify(3, 0)
