"""Check the corpus scan and the comparison rules on small exact cases."""

# ruff: file-ignore[pytest-unittest-assertion]  # Run with the standard library.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

from . import run


class TestAnalogy(unittest.TestCase):
    """Synthetic uses with explicit boundaries and different orientations."""

    def test_windows(self) -> None:
        """Count repeated uses, isolate paragraphs and cross-check the second pass."""
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    Path(__file__).with_name("scan.cpp"),
                    "-o",
                    work / "scan",
                ],
                check=True,
            )
            ids = array("I", [0, 0, 1, 2, 3, 0, 3, 2, 1, 2, 1, 0, 4, 2, 0, 3, 0])
            (work / "text").write_bytes(ids.tobytes())
            out = work / "out"
            with patch.object(run, "WORK", work):
                run.scan(work, 5, {2, 4}, out, "rows")
                rows, isolated = run.gather(out, {2})
                self.assertEqual(rows[2].uses, 4)
                self.assertEqual(isolated[2].uses, 3)
                self.assertEqual(rows[2].joint, {(1, 3): 1, (3, 1): 1, (1, 1): 1})
                self.assertEqual(rows[2].near, {1: 5, 3: 3, 4: 1})
                run.scan(work, 5, {1}, out, "count")
                self.assertIn((1, 2, 2, 2), list(run.records(out, 4)))

    def test_held_out(self) -> None:
        """An origin unique to withheld family spellings cannot win."""
        words = run.SOURCE.read_text(encoding="utf-8").split()
        for k in range(8):
            kept = set()
            removed = set()
            for i, word in enumerate(words):
                omitted = bool(run.omit(k) & (1 << (i // 2)))
                self.assertEqual(omitted, run.fold(i // 2) == k)
                (removed if omitted else kept).add(word)
            self.assertTrue(removed.isdisjoint(kept))
            masks = {(0, 1): (run.omit(k), 0), (1, 0): (run.ALL ^ run.omit(k), 0)}
            self.assertEqual(run.winners(masks, run.ALL ^ run.omit(k)), (28, [(1, 0)]))

    def test_reversal_and_swap(self) -> None:
        """The directed margin reverses and the sum is invariant to partner swaps."""
        a, b, c, d = rows = [run.Row() for _ in range(4)]
        for i, row in enumerate(rows):
            row.add(1, 2)
            for _ in range(i):
                row.add(3, 1)
        columns = [(1, 0), (0, 2)]
        self.assertEqual(run.margin(a, b, columns), -1)
        self.assertEqual(
            run.margin(a, b, columns) + run.margin(c, d, columns),
            run.margin(a, d, columns) + run.margin(c, b, columns),
        )
        masks = run.decisions(dict(enumerate(rows)), [(0, 1), (1, 0)])
        self.assertEqual(masks[(1, 0)], (2, 1))
        self.assertEqual(masks[(0, 1)], (1, 2))

    def test_ranking(self) -> None:
        """Treat tied competitors as ahead and check the conditional random pool."""
        scores = {1: Fraction(2), 2: Fraction(2), 3: Fraction(1)}
        self.assertEqual(run.rank(scores, 2), 2)
        self.assertEqual(run.rank(scores, 4), 0)
        self.assertAlmostEqual(run.chance(12, 11, 11), 10 / 11)
        self.assertAlmostEqual(run.chance(12, 11, 12), 0)
