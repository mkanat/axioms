"""Test transfer directions, display eligibility, and reader masking."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.bridges.readings import Display
from ai.training.bridges.select.fresh import Use, distinct, donor, sentences
from ai.training.bridges.select.readers import packet, review
from ai.training.bridges.select.test_select import toy


class HeldOut(unittest.TestCase):
    """Exercise exclusion and orientation independently of the large data."""

    def test_span(self) -> None:
        """Keep only complete spans with the allowed punctuation and length."""
        paragraph = [
            "One",
            ".",
            "two",
            "three",
            "four",
            "five",
            ",",
            "six",
            "!",
            "no",
            ":",
            "a",
            "b",
            "c",
            "d",
            ".",
            "a",
            "b",
            "c",
            "d",
            "e",
        ]
        self.assertEqual(list(sentences(paragraph)), [(2, paragraph[2:9])])
        self.assertEqual(list(sentences(["word"] * 23 + ["."])), [])

    def test_changes(self) -> None:
        """Reverse the known donor and use one different recipient at a time."""
        self.assertEqual(donor(toy()), 0)
        self.assertEqual(donor(toy()._replace(donor=0)), 1)
        use = Use(0, 0, "book", 3, 0, 1, "the fox ran up here .")
        edits = list(use.edits(("fox", "kitten", "man", "car")))
        self.assertEqual(len(edits), 3)
        self.assertEqual(edits[0].second, "the kitten ran up here .")
        self.assertTrue(all(d.first == use.text for d in edits))
        rows = [(toy(), use), (toy()._replace(group=1), use._replace(row=5))]
        self.assertEqual(len(distinct(rows)), 1)

    def test_batches(self) -> None:
        """Each reader gets one comparison per group and the opposite order."""
        rows = [
            Display(k, (0, i), f"left {k}", f"right {i}")
            for k in range(9)
            for i in range(1, 4)
        ]
        groups = {d.label(): d.group for d in rows}
        seen = Counter()
        for judge in ("a", "b"):
            for lines in packet(rows, "initial", judge).values():
                group_ids = [groups[line.split("\t")[0]] for line in lines]
                self.assertEqual(len(set(group_ids)), len(lines))
                for line in lines:
                    code, x, y = line.split("\t")
                    seen[(code, x, y)] += 1
        self.assertEqual(len(seen), 2 * len(rows))
        self.assertTrue(all(seen[(k, y, x)] == 1 for k, x, y in seen))
        marks = {d.label(): ("S", "S") if d.group == 1 else ("C", "S") for d in rows}
        checked = review(rows, marks)
        self.assertEqual(len(checked), 6)
        self.assertEqual(sum(d.group == 1 for d in checked), 3)
