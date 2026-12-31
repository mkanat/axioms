# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise the conditions for a long repeated ending."""

from __future__ import annotations

import unittest

from ai.training.editions.write.checks.rolling import contains, ending


class Repetition(unittest.TestCase):
    """Check the terminal run and the earlier occurrence screen."""

    def test_minimum(self) -> None:
        """Require three complete copies spanning at least twelve positions."""
        block = ("a", "b", "c", "d")
        self.assertEqual(ending(block * 3), block * 3)
        self.assertEqual(ending(("a",) * 11), ())
        self.assertEqual(ending(("a",) * 12), ("a",) * 12)
        self.assertEqual(ending(("a", "b", "c", "d", "e", "f") * 2), ())

    def test_tail(self) -> None:
        """Separate a repeated terminal fragment from one buried inside a row."""
        fragment = ("one", "two", "three", "four", ".") * 3
        self.assertEqual(ending(("start", *fragment)), fragment)
        self.assertEqual(ending((*fragment, "end")), ())
        self.assertTrue(contains(("start", *fragment, "end"), fragment))
        self.assertFalse(contains(fragment[:-1], fragment))
