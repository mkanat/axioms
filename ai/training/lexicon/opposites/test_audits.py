# ruff: file-ignore[pytest-unittest-assertion]
"""Check audit denominators, visibility and the handling of disagreements."""

from __future__ import annotations

import unittest

from ai.training.lexicon.opposites.book_packets import Passage
from ai.training.lexicon.opposites.book_readings import compare
from ai.training.lexicon.opposites.continue_pairs import Pattern
from ai.training.lexicon.opposites.replay_raw import Reader
from ai.training.lexicon.opposites.trace import opening
from ai.training.lexicon.opposites.usage import Observed, choose, conditional


class AuditTests(unittest.TestCase):
    """Exercise the checks with complete small counterexamples."""

    def test_repeated(self) -> None:
        """Separate shared endpoints, overlapping windows and book identity."""
        one = Passage(3, 50, 7, 1, 85, 8)
        self.assertTrue(one.intersects(Passage(6, 200, 9, 1, 90, 7)))
        self.assertTrue(one.intersects(Passage(3, 100, 9, 1, 90, 10)))
        self.assertFalse(one.intersects(Passage(4, 50, 9, 1, 90, 10)))

    def test_agreement(self) -> None:
        """Keep one-sided disagreement visible even when counting agreements."""
        rows = list(
            compare("x", [("AA", "AS"), ("AR", "AA"), ("AA", "AA"), ("SS", "AA")])
        )
        self.assertEqual(rows[0], "x A 4 2 3 1 1 2 1 1")

    def test_usage(self) -> None:
        """Preserve unknown answers in full denominators and remove them conditionally."""
        sample = Observed()
        sample.seen[(2, 1)] = 10
        sample.marked[(2, 1)] = 3
        sample.answers[(2, 1, 7, True)] = 1
        sample.answers[(2, 1, 8, True)] = 1
        sample.answers[(2, 1, 8, False)] = 5
        sample.answers[(2, 1, 9, False)] = 2
        sample.answers[(2, 1, 9, True)] = 1
        rows = list(sample.audit({(1, 7): 1, (1, 8): 2}).values())
        self.assertEqual(list(choose(rows, "a")[0]), [1, 3, 7, 1, 0])
        self.assertEqual(list(conditional(rows)[0]), [1, 2, 5, 1, 0])

    def test_scan(self) -> None:
        """Emit both openings even when one ends exactly at the boundary."""
        r = Reader(
            {"the": 2},
            {"west": 9},
            {
                "and": [
                    (("and",), 1, [(("the",), 4)]),
                    (("and", "the"), 2, [(("the",), 7)]),
                ]
            },
        )
        actual = list(r.emit(["the", "west", "and", "the"], 2, 30))
        self.assertEqual(actual, [(2, 31, 9, 1, 4, 2), (2, 31, 9, 2, 7, 0)])
        self.assertEqual(
            list(r.emit(["west", "and", "east"], 5, 40)), [(5, 40, 9, 1, 0, 2**32 - 1)]
        )

    def test_trace(self) -> None:
        """Use the longer visible alignment and require a complete interior."""
        words = ["", "the", "both", "and"]
        rules = [Pattern(3, 2, (1,), (3,)), Pattern(5, 2, (2, 1), (3,))]
        self.assertEqual(
            opening(["both", "the", "west", "and"], words, rules), (5, "west")
        )
        self.assertIsNone(opening(["both", "the", "west"], words, rules))
