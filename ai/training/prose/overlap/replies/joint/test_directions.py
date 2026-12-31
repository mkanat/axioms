"""Check report orientation, directional credit and strict changes."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.replies.joint.directions import (
    Decision,
    Preferences,
    groups,
)


class Directions(unittest.TestCase):
    """Exclude no cases when counting opportunities to make a change."""

    def test_constant(self) -> None:
        """Always choosing one candidate earns half after equalizing directions."""
        for n, m in product((1, 3, 10), repeat=2):
            for j in range(3):
                a, b = [0] * 3, [0] * 3
                a[j], b[j] = n, m
                fields = Decision(Preferences(*a), Preferences(*b), 5).fields()
                self.assertEqual(fields[8], "50.0000")
                self.assertEqual(fields[0], str(n + m + 5))
                self.assertEqual(fields[-2:], (str(b[2]), str(a[2])))

    def test_files(self) -> None:
        """A correct decision can favor the issued candidate in either direction."""
        data = """writer panel correct n all3
w first all 10 4/2/4
w first issued 6 3/2/1
w first rival 2 1/0/1
w first neither 2 0/0/2
w last all 3 3/0/0
w last issued 3 3/0/0
"""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "counts"
            path.write_text(data, encoding="utf-8")
            cases = [entry.fields() for _, _, entry in groups(path, "all3")]
            self.assertEqual(
                cases[0],
                (
                    "10",
                    "6",
                    "2",
                    "2",
                    "75.0000",
                    "66.6667",
                    "50.0000",
                    "62.5000",
                    "58.3333",
                    "1",
                    "1",
                ),
            )
            self.assertEqual(cases[1][8], "-")
            path.write_text(data.replace("10 4/2/4", "10 3/2/5"), encoding="utf-8")
            with self.assertRaises(ValueError):
                list(groups(path, "all3"))
