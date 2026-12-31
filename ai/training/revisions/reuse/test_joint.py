# ruff: file-ignore[pytest-unittest-assertion]
"""Test the supplementary two-change study independently of Wikipedia."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING

from ai.training.revisions.reuse.background import Others, Pair
from ai.training.revisions.reuse.choices import whole
from ai.training.revisions.reuse.exchange import Passage, tokens
from ai.training.revisions.reuse.issue import Article, blind
from ai.training.revisions.reuse.joint import STATES, label, select

if TYPE_CHECKING:
    from ai.training.revisions.reuse.joint import Options, Selection


def example(old: str, new: str, *rows: str) -> dict[Selection, Options]:
    """Collect only material available at issuance."""
    head = Pair(1, 2, 0, 0, Passage(tokens(old), tokens(new)))
    return dict(select(blind(Article(head, list(rows)), Others(None))))


class Joint(unittest.TestCase):
    """Exercise position comparisons, intervention choices and local truth."""

    def test_independent(self) -> None:
        """Verify each of four outcomes and keep ambiguity explicit."""
        old = "Since 2014 , there were 45 red birds ."
        new = "Since 2024 , there were 80 red birds ."
        row = "Since 2014 , there were 45 green birds ."
        item = example(old, new, row, row)[("bridge", "partial")]
        self.assertEqual(item.row, 0)
        self.assertEqual(item.signed, 1)
        self.assertEqual(item.proposals()["hold"], 0)
        self.assertEqual(item.proposals()["complete"], 3)
        before = whole([row])
        for state, s in zip(STATES, item.full, strict=True):
            self.assertEqual(label(before, whole([s]), item.local), state)
        self.assertEqual(label(whole([row, row]), before, item.local), "unresolved")
        self.assertEqual(label(before, whole(item.full[:2]), item.local), "unresolved")
        self.assertEqual(label(before, whole(["unrelated"]), item.local), "unresolved")

    def test_lengths(self) -> None:
        """Allow changed widths and distinguish intervening words from distance."""
        x = "Northbridge welcomes former city worker team"
        y = "North Bridge welcomes former town staff team"
        item = example(x, y, x)[("distance", "all")]
        self.assertEqual(item.full[3], y)
        self.assertEqual(label(whole([x]), whole([y]), item.local), "both")
        z = "Northbridge hosts local city worker team"
        self.assertIn(("different", "all"), example(x, y, z))
        z = "Northbridge hosts city worker team"
        self.assertIn(("moved", "all"), example(x, y, z))
        z = "Northbridge hosts a large and very diverse city worker team"
        self.assertEqual(example(x, y, z), {})

    def test_repeated(self) -> None:
        """Do not count two instances of a single earlier change."""
        x = "Near a spring on the road"
        y = "Near a fountain on the road"
        self.assertEqual(example(x, y, "spring in spring"), {})
