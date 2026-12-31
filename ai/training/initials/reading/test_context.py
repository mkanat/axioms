"""Check the distinction between a proposed spelling and independent later use."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import unittest

from ai.training.initials.again import uses
from ai.training.initials.reading.context import category, matched
from ai.training.initials.reading.packet import Display
from ai.training.initials.scan import Example


class ActualText(unittest.TestCase):
    """Keep the author's spelling and the closing punctuation separate."""

    def test_other_positions(self) -> None:
        """The actual answer and subsequent labels cannot count as ordinary reuse."""
        e = Example(10, 2, ("North", "Shore"), ("NS", ")", "and", "Central", "(", "CC"))
        lines = [
            ["North", "Shore", "(", "NS", ")", "and", "Central", "(", "CC", ")"],
            ["CC", "on", "the", "Coast"],
            ["Coastal", "Route", "(", "NS", ")"],
        ]
        u = uses(lines, 10, e)
        self.assertNotIn("NS", u.after)
        self.assertIn("CC", u.after)
        self.assertIn("CC", u.elsewhere)
        self.assertNotIn("NS", u.before)
        self.assertIn("North", u.before)

    def test_first_only(self) -> None:
        """Preserve first-token hits with a different second token."""
        e = Example(10, 2, ("North", "Shore"), ("NS", ")"))
        self.assertEqual(category(e, "NS"), "exact")
        self.assertEqual(category(e, "NC"), "different_short")
        self.assertEqual(category(e._replace(later=("NS", ",")), "NS"), "same_first")
        self.assertEqual(
            category(e._replace(later=("NZ", ",")), "NS"), "other_uppercase"
        )
        self.assertEqual(category(e._replace(later=("or",)), "NS"), "ordinary")
        self.assertEqual(category(e._replace(later=()), "NS"), "ordinary")

    def test_letters(self) -> None:
        """Equal lengths need different letters to make a comparison."""
        p = Display(("North", "Coastal", "Shore"), "NCS )")
        self.assertTrue(matched(p, p._replace(ending="CSN )")))
        for x in ("abc )", "NCS )", "NCS (", "NS )"):
            self.assertFalse(matched(p, p._replace(ending=x)))
