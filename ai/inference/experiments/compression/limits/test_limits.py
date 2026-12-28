"""Check enumeration sizes independently of the construction."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from unittest import TestCase

import torch
from ai.inference.experiments.compression.limits.verify import verify


class LimitTests(TestCase):
    """Exercise the smallest case and all 15-bit models."""

    def test_counts(self) -> None:
        """The returned counts are models, independent binary weights and questions."""
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        self.assertEqual(verify(3), (2, 1, 3))
        self.assertEqual(verify(7), (32768, 15, 105))
        with self.assertRaises(ValueError):
            verify(8)
