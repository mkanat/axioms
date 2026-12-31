"""Check reassignment, splitting and reporting with invented short symbols."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import unittest
from collections import Counter
from typing import override
from unittest.mock import patch

from ai.training.movement_letters.compete.measure import total
from ai.training.movement_letters.compete.reconsider import Context, Origin
from ai.training.movement_letters.compete.write import presentation
from ai.training.movement_letters.cuts import Rule
from ai.training.movement_letters.motions import Inventory
from ai.training.movement_letters.shorter.discover import Pair
from ai.training.movement_letters.shorter.matrix import Matrix, Reading


class TestCompetition(unittest.TestCase):
    """Check support and ensure new divisions always preserve the source letters."""

    @override
    def setUp(self) -> None:
        """Build one shared opening with two possible full forms."""
        roles = Inventory(frozenset({"a", "b"}), frozenset({"op", "ip"}))
        book = Matrix(
            [Pair("a", h, "p", "xy", ".", "1", "2") for h in ("op", "op", "ip")],
            roles.heads,
        )
        book.allowed["p"] = roles.heads
        book.first["ip"]["xy"] = 1
        book.first["ip"]["x"] = 4
        book.first["op"]["x"] = 2
        book.second["ip"]["y"] = 1
        with (
            patch(
                "ai.training.movement_letters.compete.reconsider.roles",
                return_value=roles,
            ),
            patch.object(Rule, "load", return_value=Rule("inferred", {})),
        ):
            self.context = Context(book)
        self.context.usage.update({"x": 20, "y": 5, "xy": 3})
        self.context.pairs["x y"] = 2
        self.context.distinct.update({"ip xy": 1, "ip x": 2})
        self.short = Reading.at(("ap", "xy"), "a", "p")
        self.item = Origin("short", ("ap", "xy"), "ip", self.short)

    def test_join(self) -> None:
        """The combined W needs two openings and an advantage over U."""
        c = self.context
        c.support["pxy"] = 1
        c.usage["pxy"] = 5
        self.assertFalse(c.join(self.short, "together"))
        self.assertEqual(c.join(self.short, "mass_only"), ("a", "pxy"))
        c.support["pxy"] = 2
        self.assertEqual(c.join(self.short, "together"), ("a", "pxy"))
        c.usage["pxy"] = 3
        self.assertFalse(c.join(self.short, "together"))

    def test_both_orders(self) -> None:
        """The same offsets can guide both source marks."""
        for row, end in ((("a", "ip", "xy"), "."), (("ip", "a", "xy"), "?")):
            origin = self.context.origin(row, end)
            if origin is None:
                self.fail("Missing revision")
            self.assertEqual(
                self.context.separate(origin, "column"), (*row[:2], "x", "y")
            )
            self.assertEqual(origin.head, "ip")

    def test_column(self) -> None:
        """Losing just the second witness excludes a split."""
        self.context.book.second["ip"]["y"] = 0
        self.assertFalse(self.context.separate(self.item, "column"))
        self.assertEqual(self.context.separate(self.item, "both"), ("ap", "x", "y"))

    def test_revisit(self) -> None:
        """Changing the origin can change a spelling decision as well."""
        first = self.context.revise(self.item, "fixed")
        revised = self.context.revise(self.item, "again")
        if first is None:
            self.fail("Missing revision")
        if revised is None:
            self.fail("Missing revision")
        self.assertEqual(first.row, revised.row)
        self.assertEqual(("ip", "op"), (first.head, revised.head))
        self.assertEqual(
            presentation(("ip", "a", "xy", "?"), self.item, revised),
            ("ip", "a", "x", "y", "?"),
        )
        self.assertFalse(presentation((), self.item, revised))

    def test_observed_whole(self) -> None:
        """An adjacent pair is retained only when its concatenation also occurs."""
        self.context.pairs.clear()
        rows = [("x", "y"), ("r", "s")]
        with patch.object(Rule, "rows", return_value=rows):
            self.context.count()
        self.assertEqual(self.context.pairs, Counter({"x y": 1}))

    def test_losses(self) -> None:
        """Pool negative changes without dropping them."""
        self.assertEqual(total([Counter(x=-3), Counter(x=2)])["x"], -1)
