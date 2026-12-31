"""Audit the paragraph selection, sparse ledgers and evaluation strata."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from ai.training.allpairs.continuing.run import MISSING

from .run import Opening, choose
from .score import Case, Score, override, trim


class TestArticles(unittest.TestCase):
    """Check independent selection and historical comparison properties."""

    def test_choose(self) -> None:
        """Include End immediately after the cut and skip 31-token paragraphs."""
        rows = choose([2, 35, 67, 108, 141], ["a", "b", "a", "c"])
        best = min([Opening("a", 0, 2), Opening("a", 2, 67)], key=Opening.key)
        self.assertEqual(rows, [best, Opening("c", 3, 108)])
        self.assertEqual(rows[-1].request, 32 + 31 + 40 + 31)

    def test_ledger(self) -> None:
        """Include a real End while preserving abstentions and absent records."""
        table = [4, 9, 5, 1, 0, 0, 0, 8, *([MISSING] * 6), 15, 0, 0, 0, 0, 0, 0]
        for q in range(20):
            self.assertEqual(
                override(table, q, [4]), {4: [9, 5, 1, 0], 8: [], 15: [0]}.get(q, [4])
            )
        self.assertEqual(trim([12, 0, 0, 0, 0, 0]), [12, 0])
        with self.assertRaises(ValueError):
            override(table[:-1], 4, [])

    def test_counts(self) -> None:
        """Count a shorter wrong answer as a miss even after a right beginning."""
        s = Score()
        s.add([0], [], [0])
        s.add([3, 0], [3, 1], [3, 1])
        s.add([1], [8], [9])
        self.assertEqual(s, Score(3, 1, 3, 1, 1))
        short = Case(
            [3, 0],
            [],
            clean=True,
            absent=False,
            alpha=True,
            choices={},
            prior={1: {"strong": [3]}, 6: {"strong": [3, 0]}},
        )
        self.assertEqual(short.answers(1), {"strong": [3]})
        self.assertFalse(short.answers(6))
