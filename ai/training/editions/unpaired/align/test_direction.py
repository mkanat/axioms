# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test two distinct effects of tied paths after exchanging the editions."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.editions.unpaired.align.direction import compare
from ai.training.editions.unpaired.align.recheck import projected, verify
from ai.training.editions.unpaired.align.run import discover
from ai.training.editions.unpaired.controls import Inventories


class DirectionTest(unittest.TestCase):
    """Two repeated positions can change eligibility without changing the score."""

    def test_different_paths(self) -> None:
        """Recover an extra pair on exchange and change a path on another."""
        left = ("a a b", "u v w", "sun moon cloud", "last low high", "tiny low high")
        right = ("a b a", "u w v", "sun moon cloud", "last dark high", "tiny dark high")
        key = dict(zip(left, right, strict=True))
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            x, y = base / "left.txt", base / "right.txt"
            x.write_text(
                "\n".join(sorted((*left, *(["dust"] * 100)))) + "\n", encoding="utf-8"
            )
            y.write_text(
                "\n".join(sorted((*right, *(["dust"] * 100)))) + "\n", encoding="utf-8"
            )
            main, switched = base / "align", base / "other"
            discover(x, y, main, core=True)
            discover(y, x, switched, core=True)
            data = Inventories.open(base)
            projected(data, main)
            projected(data.swap(), switched)
            self.assertEqual(len(verify(data, main, "first")), 4)
            self.assertEqual(len(verify(data.swap(), switched, "first")), 5)
            result = compare(
                "fixture",
                "first",
                main,
                switched,
                lambda s: key[" ".join(data.left[s[0]])] == " ".join(data.right[s[1]]),
            )
            self.assertEqual((result.both, result.paths_changed), (4, 1))
            self.assertEqual((result.main_only, result.exchanged_only), (0, 1))
            self.assertEqual(
                (result.both_correct, result.exchanged_only_correct), (4, 1)
            )
            self.assertEqual((result.links_both, result.links_main_only), (1, 0))
            (main / "first.tsv").write_text("incorrect\tpassage\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Indices"):
                verify(data, main, "first")
