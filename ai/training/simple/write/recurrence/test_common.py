# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise common-length truncation and new-word claims."""

from __future__ import annotations

import unittest
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.simple.write.recurrence.common import check, flags, inspect
from ai.training.simple.write.recurrence.run import Prompt

if TYPE_CHECKING:
    from ai.training.simple.write.recurrence.common import Counts


class Comparisons(unittest.TestCase):
    """Use a source with both a legitimate and an unsupported introduction."""

    prompt = Prompt("8", 0, ("winter", "lake"), ("winter",), ("lake", "froze", "12"))

    def test_introduction(self) -> None:
        """The entire reply up to the introduction must agree."""
        x = flags(self.prompt, ("lake", "froze", "13"))
        self.assertTrue(x.outside_number)
        self.assertTrue(x.introduced_letter)
        self.assertFalse(x.outside_letter)
        y = flags(self.prompt, ("summer", "froze", "12"))
        self.assertTrue(y.outside_letter)
        self.assertFalse(y.introduced)

    def test_common(self) -> None:
        """Remove trailing words on the longer side, including after an immediate pass."""
        totals: Counts = defaultdict(Counter)
        replies = {"paired": ("lake", "cold", "15"), "other": ("12",), "none": ()}
        inspect(totals, self.prompt, replies)
        self.assertEqual(totals[("8", "none", "all", "outside")]["common"], 0)
        self.assertEqual(totals[("8", "other", "all", "outside")]["paired"], 0)
        self.assertEqual(totals[("8", "paired", "all", "outside")]["paired"], 1)
        r = {
            "group": "8",
            "n": "1",
            "words": "3",
            "outside_cases": "1",
            "outside_number": "1",
            "repeat": "0",
        }
        check(totals, r)
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            check(totals, r | {"outside_number": "2"})

    def test_full(self) -> None:
        """Match 36 real placements on both sides regardless of success."""
        totals: Counts = defaultdict(Counter)
        replies = {
            "paired": ("lake",) * 36,
            "other": ("15",) * 36,
            "short": ("ice",) * 35,
        }
        inspect(totals, self.prompt, replies)
        self.assertEqual(totals[("8", "other", "full", "outside")]["added"], 1)
        self.assertEqual(totals[("8", "other", "full", "repeat")]["removed"], 0)
        self.assertNotIn(("8", "short", "full", "repeat"), totals)
