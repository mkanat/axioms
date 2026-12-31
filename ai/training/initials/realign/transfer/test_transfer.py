"""Verify the controls, agreement of source assignments and exact paired counts."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import unittest
from unittest.mock import patch

from ai.training.initials.realign.learn import Input
from ai.training.initials.realign.transfer import build
from ai.training.initials.realign.transfer.build import (
    Entry,
    Inventory,
    Reader,
    links,
    rotate,
)
from ai.training.initials.realign.transfer.predict import HEADER
from ai.training.initials.realign.transfer.score import Count


class TestExtensions(unittest.TestCase):
    """Exercise source isolation, controls and exact first-two-position accounting."""

    def test_opposite(self) -> None:
        """Read the opposite quarter and never the opposite article half."""
        data = [
            Input("0", ("Omega", "of", "Medicine"), "OM", ("101",)),
            Input("1", ("Beta", "of", "Medicine"), "OM", ("11",)),
            Input("2", ("Omega", "of", "Medicine"), "OM", ("101",)),
            Input("3", ("Omega", "of", "Medicine"), "OM", ("101",)),
        ]
        with (
            patch.object(build, "inputs", return_value=data),
            patch.object(build, "markers", return_value={"01": set(), "23": set()}),
            patch("builtins.print"),
        ):
            reader = Reader()
        words = ("Omega", "of", "Medicine")
        choices = ("11", "101")
        self.assertEqual(reader.masks(words, choices, 0)["cross"], "11")
        self.assertEqual(reader.masks(words, choices, 1)["cross"], "101")
        self.assertEqual(reader.masks(words, choices, 2)["cross"], "101")

    def test_clip(self) -> None:
        """Keep unselected words in the name and clip only for the control."""
        words = ("A", "Board", "of", "Health")
        a = links(words, "BH", {"near": "101"})
        b = links(words, "BH", {})
        self.assertEqual(
            a, {"near": "Board of Health", "tail": "of Health", "clip": "of Health"}
        )
        self.assertEqual(b, {"tail": "of Health"})
        self.assertFalse(links(("Board", "(", "Health"), "BH", {"near": "101"})["near"])

    def test_pages(self) -> None:
        """Count duplicate definitions separately only for the raw writer."""
        table = Inventory()
        key = ("23", "UP")
        for page in ("1", "1", "1"):
            table.add(page, key, {"near": "Upper Path"})
        for page in ("2", "3"):
            table.add(page, key, {"near": "Union Point"})
        data = table.book()[key]
        self.assertEqual(data.names["near"], "Upper Path")
        self.assertEqual(data.names["page"], "Union Point")
        self.assertEqual((data.count, data.pages, data.competitors), (3, 1, 2))

    def test_groups(self) -> None:
        """Group the rotated comparison by source half, initial and length."""
        names = {
            ("01", "FO"): "First Option",
            ("01", "FA"): "First Avenue",
            ("23", "FO"): "Field Officer",
            ("01", "FAA"): "First Avenue Association",
            ("01", "AB"): "Amber Bell",
        }
        book = {key: Entry(1, 1, 1, {"near": label}) for key, label in names.items()}
        rotate(book)
        self.assertEqual(book[("01", "FO")].names["rotate"], "First Avenue")
        self.assertEqual(book[("01", "FA")].names["rotate"], "First Option")
        self.assertEqual(book[("23", "FO")].names["rotate"], "Field Officer")
        self.assertEqual(book[("01", "AB")].names["rotate"], "Amber Bell")

    def test_pair(self) -> None:
        """Preserve different misses and the whole baseline on untouched openings."""
        data = Count()
        data.add("a b", "x y", "a b", "a b")
        data.add("a c", "a b", "a b", "a b")
        data.add("a c", "x d", "a c", "a b")
        data.add("a b", "a b", "x d", "a b")
        self.assertEqual(data.values(2), (2, 2, 3, 1, 1, 2, 1, 1))

    def test_schema(self) -> None:
        """Use distinct columns for target page ID and per-source-page voting."""
        self.assertEqual(len(HEADER), len(set(HEADER)))
        self.assertIn("page", HEADER)
        self.assertIn("page_id", HEADER)


if __name__ == "__main__":
    unittest.main()
