# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify the single-site comparison and its matched controls."""

from __future__ import annotations

import unittest
from typing import override

from ai.training.recurrence.single.replay import MISSING, strategies, witness


class Tests(unittest.TestCase):
    """Use unequal opening widths and distinctive first choices."""

    @override
    def setUp(self) -> None:
        """Make the two writers supply different replies to one opening."""
        self.earlier = dict.fromkeys(("row", "cut", "frame", "w", "b", "c"), "2")
        self.earlier.update(move="earlier", move_vote="2 1 4 5")
        self.latest = {
            **self.earlier,
            "matched": "8",
            "move": "new",
            "move_vote": "1 1 2 6",
            "literal": "literal",
            "after": "after",
            "column": "columns",
            "step": "step",
            "step_vote": "4 0 4 2",
        }

    def test_strict(self) -> None:
        """Prefer the literal reply on equal width, unless the winning reply moves."""
        a = dict(strategies(self.earlier, self.latest, 8))
        self.assertNotIn("longer_return", a)
        self.assertNotIn("chosen_literal", a)
        self.assertEqual(a["longer_return_column"], "step")
        self.assertEqual(a["match"], "new")
        self.assertEqual(a["earlier"], "earlier")
        b = dict(strategies(self.earlier, self.latest, 7))
        self.assertEqual(b["longer_return"], "new")
        self.assertEqual(b["chosen_literal"], "literal")
        self.assertEqual(b["chosen_after"], "after")

    def test_single(self) -> None:
        """Accept a single return and keep the literal controls on the same cut."""
        self.latest["move_vote"] = "1 1 2 3"
        a = dict(strategies(self.earlier, self.latest, 20))
        self.assertEqual(a["longer_return"], "new")
        self.assertEqual(a["chosen_literal"], "literal")
        self.assertNotIn("shared", a)
        self.assertNotIn("longer", a)

    def test_six(self) -> None:
        """Locate the witness by the final token while respecting row boundaries."""
        v = [0] * 8 * 16
        v[6 * 8] = 6
        v[6 * 8 + 3] = 99
        v[7 * 8] = 5
        v[15 * 8] = 8
        v[15 * 8 + 3] = 45
        self.assertEqual(
            list(witness([2, 11, 20], v)),
            [94, 0] + [MISSING] * 6 + [0, 40] + [MISSING] * 6,
        )
        with self.assertRaisesRegex(ValueError, "Wrong ledger length"):
            list(witness([2, 20], v))

    def test_join(self) -> None:
        """Reject a different key even with the same cut."""
        with self.assertRaisesRegex(ValueError, "Different openings"):
            dict(strategies(self.earlier, {**self.latest, "w": "4"}, 6))
