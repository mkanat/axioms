# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test overlapping notions of new wording for a fixed donor set."""

from __future__ import annotations

import unittest

from ai.training.descriptions.write.direction.novel import Case, Count, Target, fresh
from ai.training.descriptions.write.direction.paths import Run, Trace
from ai.training.descriptions.write.direction.run import Detail
from ai.training.descriptions.write.score import Answer


class TestNovel(unittest.TestCase):
    """Use explicit articles to keep local and corpus-wide absence distinct."""

    def test_flags(self) -> None:
        """The completed wording can be new after transfer but present in a donor."""
        target = Target((0, 0, 0, 0), missing_pair=False, pieces=2)
        correct = ("soft", "warm", "tone")
        row = Case(
            11,
            target,
            correct,
            {"open_left": Answer("end", correct)},
            {"open_left": Detail(4)},
            {"open_left"},
            (0, 1, 2, 3),
        )
        observations = Count()
        observations.add(row, "open_left", None)
        observations.add(row, "open_left", None)
        v = observations.report("open_left")
        self.assertEqual(v["local"], 0)
        self.assertEqual(v["unseen_exact"], 2)
        self.assertEqual(v["unique_exact"], 1)
        self.assertEqual(v["both"], 0)

    def test_proof(self) -> None:
        """An unaltered reopening must witness every neighboring pair."""
        target = Target((0, 0, 0, 0), missing_pair=False, pieces=2)
        correct = ("soft", "warm", "tone")
        row = Case(
            12,
            target,
            correct,
            {"open_left_raw": Answer("end", correct)},
            {"open_left_raw": Detail(4, new=1)},
            {"open_left_raw"},
            (0, 1, 2, 3),
        )
        path = Trace((Run(0, 2, 1), Run(2, 4, 3)), 1)
        observations = Count()
        observations.add(row, "open_left_raw", path)
        v = observations.report("open_left_raw")
        self.assertEqual(v["both_exact"], 1)
        self.assertEqual(v["two_exact"], 1)
        self.assertEqual(v["single_support"], 1)
        bad = row._replace(target=target._replace(missing_pair=True))
        with self.assertRaises(ValueError):
            Count().add(bad, "open_left_raw", path)

    def test_catalog(self) -> None:
        """Reject a wrong target inventory even when the article ID agrees."""
        target = Target((2, 5, 3, 1), missing_pair=False, pieces=1)
        row = "12\t0\t0\t0\t0\t0\t2\t5\t3\t1\n"
        self.assertTrue(fresh(row, 12, target))
        with self.assertRaises(ValueError):
            fresh(row, 13, target)
        with self.assertRaises(ValueError):
            fresh(row, 12, target._replace(inventory=(2, 5, 4, 1)))
