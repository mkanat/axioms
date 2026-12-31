# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the matched order comparison, including agreement on a wrong change."""

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.prose.joint.check.comparable import Answers, Totals, matching
from ai.training.prose.joint.check.orders import (
    ORIGINAL,
    REFLECTED,
    STRICT,
    Choice,
    Query,
)
from ai.training.prose.joint.check.replay import Record


class Comparable(unittest.TestCase):
    """Check the nesting and conditioning of eligible changes."""

    def test_match(self) -> None:
        """Hold the ending, selection, trigger and literal rival fixed."""
        base = Record(123, 3, 4, 17, 0, 2)
        q = Query(0, 1, 4, (7, 3, 3, 2, 1, 8, 9, 10), 11, base, Record())
        choices = [
            Choice(0, ORIGINAL | STRICT, 11, base),
            Choice(0, REFLECTED, 23, base),
            Choice(0, STRICT, 11, base),
            Choice(0, STRICT, 11, base._replace(rank=25)),
            Choice(0, STRICT, 12, base._replace(votes=2)),
            Choice(0, STRICT, 13, base._replace(address=127)),
            Choice(0, STRICT, 14, base),
            Choice(0, STRICT, 15, base._replace(rank=24)),
        ]
        groups = matching(q, choices, 14)
        self.assertEqual(groups["changed"], Counter([11, 11, 12, 13]))
        self.assertEqual(groups["rank"], Counter([11, 12, 13]))
        self.assertEqual(groups["ballot"], Counter([11, 13]))
        with self.assertRaises(ValueError):
            matching(q, choices, 11)

    def test_scope(self) -> None:
        """Separate rivals, shared wins, common losses, and the two expectations."""
        trials = Totals()
        others = Counter([0, 0, 11, 12])
        for actual in (10, 11, 0, 13):
            trials.add(Answers(10, 11, actual, 1), others)
        self.assertEqual((trials.one, trials.ordinary), (1, 1))
        self.assertEqual(trials.shared, [0.25])
        self.assertEqual(trials.order_results, [0, 0.25, 0.5, 0])
        self.assertEqual(trials.word_results, [0, 1 / 3, 1 / 3, 0])
        with self.assertRaises(ValueError):
            trials.add(Answers(0, 11, 10, 1), others)
