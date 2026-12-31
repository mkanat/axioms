# ruff: file-ignore[pytest-unittest-assertion]
"""Check literal votes, position controls, balancing and evaluation-only metadata."""

from __future__ import annotations

import csv
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import matched, rivals
from ai.training.simple.align.test_align import data


class RivalTests(unittest.TestCase):
    """Pair the true subject with a title lure and check all score conventions."""

    def test_counts(self) -> None:
        """Require exactly one supporting row per unique raw presentation."""
        tokens = [
            b"one Red point A one blue blue",
            b"one Red point A one blue blue",
            b"blue new word blue blue blue blue",
            b"Blue Red RED was green blue . one green",
            b"filler unseen current subject green green blue",
        ]
        ids: dict[str, int] = {}
        listed = [rivals.packed(q, ids) for q in tokens[:-1]]
        full = set.union(*(rivals.keys(q) for q in listed))
        lower = set.union(
            *(rivals.keys(rivals.project(q, hidden=True)) for q in listed)
        )
        v, h = rivals.counts(iter(tokens), ids, (full, lower))
        for hidden, actual, selection in ((False, v, full), (True, h, lower)):
            expected: Counter[int] = Counter()
            for raw in set(tokens):
                words = rivals.project(rivals.packed(raw, ids), hidden=hidden)
                expected.update(rivals.keys(words) & selection)
            self.assertEqual(expected, actual)

    def test_distances(self) -> None:
        """Keep masked words as gaps and reflected positions separate."""
        x = rivals.Mass((1, 0, 2, 3, 0))
        y = rivals.Mass((1, 0, 2, 3, 4))
        z = rivals.Mass((3, 2, 0, 1))
        frequencies: rivals.Frequencies = Counter(), Counter()
        yes = rivals.compare(x, y, frequencies)
        no = rivals.compare(x, z, frequencies)
        self.assertEqual(yes["near"], (3,))
        self.assertEqual(no["near"], (0,))
        self.assertEqual(no["near_reflected"], (3,))
        self.assertEqual(yes["longest"], (2,))
        self.assertEqual(yes["adjacent"], (1,))
        self.assertEqual(yes["near_bag"], no["near_bag"])
        self.assertEqual(yes["bag"], no["bag"])
        self.assertEqual(yes["shift"], no["reflected"])

    def test_width(self) -> None:
        """Trim unequal openings without repacking their coordinates."""
        first = (0, 0, 4, 2, 0, 1)
        self.assertEqual(matched.prefix(first, 2), (0, 0, 4, 2))
        self.assertEqual(matched.prefix(first, 0), ())
        result = matched.judge((first, first, (4, 2)), hidden=False)
        self.assertEqual(result["length"], 1)
        self.assertEqual(result["surviving"], 1)
        self.assertEqual(result["quota_bag"], 0)
        self.assertEqual(result["end_bag"], -1)
        self.assertEqual(
            matched.judge((first, first, (4, 2)), hidden=True)["quota_bag"], 0
        )

    def test_choice(self) -> None:
        """Retain a case where matching the very start selects the wrong candidate."""
        with TemporaryDirectory() as t:
            folder = Path(t)
            work = folder / "work"
            diff = folder / "different"
            data(folder, "train", "en", ["Clouds"])
            data(folder, "train", "simple", ["Clouds"])
            texts = {
                "en.txt": "Plant has a green leaf with many seeds",
                "simple.txt": "Apple has a green leaf with many seeds",
                "rival.en.txt": "Apple is a company selling many computers",
                "rival.simple.txt": "",
                "rival.simple.meta": "",
                "marks": "0",
                "rival.en.marks": "1",
                "overlap": "-\t-\t-\t-\t-\t0\t0\t7\t1",
            }
            for file, text in texts.items():
                (diff / ("train." + file)).write_text(text + "\n", encoding="utf-8")
            rivals.run("train", folder, work)
            matched.run("train", folder, work)
            result = work / "train" / "rivals"
            with (result / "judged.tsv").open(encoding="utf-8") as f:
                v, h = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual(v["first"], "-1")
            self.assertEqual(v["places"], "1")
            self.assertEqual(h["first"], "0")
            self.assertEqual(h["places"], "1")
            self.assertIn("wrong_start", h["groups"].split(","))
            self.assertNotIn("wrong_no_six", h["groups"].split(","))
            with (result / "matched.tsv").open(encoding="utf-8") as f:
                votes = list(csv.DictReader(f, delimiter="\t"))
            self.assertTrue(any(r["group"] == "marked" for r in votes))
