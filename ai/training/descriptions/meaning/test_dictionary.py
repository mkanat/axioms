# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Inspect either source of a stand-alone small correspondence list."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.meaning.dictionary import arrange, find


class TestDictionary(unittest.TestCase):
    """Keep the complete expression and measure distances from its nearer end."""

    def test_near(self) -> None:
        """Reversing the sign changes which end faces the origin."""
        self.assertEqual(arrange("stone bay", -3), "stone bay _ _ [K]")
        self.assertEqual(arrange("stone bay", 3), "[K] _ _ stone bay")
        self.assertEqual(arrange("ilric", -1), "ilric [K]")
        self.assertEqual(arrange("ilric", 1), "[K] ilric")
        with self.assertRaises(ValueError):
            arrange("ilric", 0)

    def test_lookup(self) -> None:
        """Return all widths of partner but no split or partial query."""
        with TemporaryDirectory() as path:
            table = Path(path) / "words"
            table.write_text(
                "x\ty\nstone bay\tilric\nstone bay\tnew isle\n", encoding="utf-8"
            )
            self.assertEqual(
                [r["y"] for r in find("x", "Stone  BAY", table)], ["ilric", "new isle"]
            )
            self.assertEqual(
                [r["x"] for r in find("y", "NEW Isle", table)], ["stone bay"]
            )
            self.assertEqual(list(find("x", "stone", table)), [])
            self.assertEqual(list(find("x", "ilric", table)), [])


if __name__ == "__main__":
    unittest.main()
