"""Check repeat labels without reading any Wikipedia data."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # stdlib

from __future__ import annotations

import unittest

from ai.training.corpus.revisions import overlap


class RepeatTests(unittest.TestCase):
    """Exercise both training partitions and unique development witnesses."""

    def test_partitions(self) -> None:
        """Separate repeated pages from the union without treating absence as a hit."""
        rows = ["1 3 4 -1", "2 -1 -1 0", "3 0 -1 2"]
        found = overlap.read(rows, (4, 4, 5, 3))
        self.assertEqual(found[1].panels(), ("all", "train_repeat", "any_repeat"))
        self.assertEqual(found[2].panels(), ("all", "no_train_repeat", "any_repeat"))
        self.assertTrue(found[3].newer)
        self.assertFalse(found[3].older)
        self.assertTrue(found[3].development)
        self.assertEqual(overlap.NONE.panels(), ("all", "no_train_repeat", "no_repeat"))

    def test_invalid_witnesses(self) -> None:
        """A development comparison cannot already know a later partition."""
        for rows in (
            ["0 1 1 0"],
            ["0 -1 -1 -1"],
            ["0 1 0 -1"] * 2,
            ["1 2 1 -1"],
            ["2 -1 0 -1"],
        ):
            with self.assertRaises(ValueError):
                overlap.read(rows, (2, 2, 2, 0))
