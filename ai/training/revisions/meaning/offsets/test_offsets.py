# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify boundary displacement, matched alternatives and novel-position accounting."""

from __future__ import annotations

import unittest

from ai.training.revisions.meaning.offsets.audit import confirm
from ai.training.revisions.meaning.offsets.contrasts import Candidate, eligible
from ai.training.revisions.meaning.offsets.inventory import Exchange, Occurrence
from ai.training.revisions.meaning.offsets.positions import (
    Forecast,
    equalize,
    occupied,
    offers,
    visits,
)
from ai.training.revisions.meaning.offsets.score import Tally

FIRST = Exchange(1, 2, 10, 100, 80, 10, 101, 0, 1, 3, 0)
SECOND = Exchange(1, 3, 10, 100, 160, 13, 102, 0, 1, 0, 0)
THIRD = Exchange(1, 4, 10, 100, 160, 14, 103, 1, 1, 0, 0)
NAMES = ["", "river", "creek", "stream", "ocean"]


class PositionTests(unittest.TestCase):
    """Counterexamples for each kind of apparent movement."""

    def test_end(self) -> None:
        """Increasing internal width must leave both exterior distances unchanged."""
        row = Occurrence(101, 700, 17, 3, 3, 1, 1, 1, 2)
        self.assertEqual(row.offsets(9, 10), (0, 0))
        self.assertEqual(row._replace(left=0, after=5).offsets(9, 12), (2, 0))
        self.assertEqual(row._replace(right=0).offsets(9, 8), (0, -2))
        self.assertEqual(row._replace(left=0, right=0, after=2).offsets(9, 10), (-1, 1))
        with self.assertRaisesRegex(ValueError, "boundary"):
            row.offsets(9, 11)

    def test_categories(self) -> None:
        """Match every changed side in the main contrast and permit only fixed controls."""
        confirm("position", FIRST, SECOND)
        confirm("other", SECOND, THIRD)
        confirm("joint", FIRST, THIRD)
        with self.assertRaisesRegex(ValueError, "category"):
            confirm("position", FIRST, THIRD)
        with self.assertRaisesRegex(ValueError, "sides"):
            confirm("position", FIRST, SECOND._replace(right=0))
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            confirm("other", SECOND, THIRD._replace(x=4, y=1))

    def test_match(self) -> None:
        """Control page count, signed agreement, position and shared spelling."""
        a = Candidate(2, 80, FIRST)
        b = Candidate(3, 160, SECOND)
        self.assertTrue(eligible(a, b, NAMES, position=True))
        for alternative in (
            b._replace(y=2),
            b._replace(frequency=161),
            b._replace(event=SECOND._replace(signed=11)),
            b._replace(event=THIRD),
        ):
            self.assertFalse(eligible(a, alternative, NAMES, position=True))

    def test_ordinary(self) -> None:
        """Exclude shared pages before recognizing a match."""
        a = {1: (7, 8, 9, 10), 2: (1, 2, 3, 4)}
        b = {1: (7, 8, 9, 10), 3: (1, 4, 5, 6)}
        self.assertEqual(visits(a, b, 1), {3: b[3]})
        self.assertEqual(
            occupied([(1, 0, 0, 3), (1, 3, 0, 3)]), {(0, 1), (3, 3), (1, 3)}
        )
        with self.assertRaisesRegex(ValueError, "signed"):
            visits(a, b, 5)

    def test_equalize(self) -> None:
        """Judge the same number of unique new positions regardless of direction."""
        a = {(0, 1), (0, 2), (1, 3), (3, 5)}
        b = {(1, 3), (3, 2), (1, 4)}
        u, v = equalize(1, a, b)
        self.assertEqual((v, u), equalize(1, b, a))
        self.assertTrue(u <= a - b and v <= b - a)
        self.assertEqual((len(u), len(v)), (2, 2))

    def test_unavailable(self) -> None:
        """Exclude the boundaries and forbidden single terms before matching counts."""
        self.assertEqual(offers([(1, 3, 5, 2), (5, 3, 0, 2)], {1, 2, 5}), {(1, 3)})

    def test_count(self) -> None:
        """Give tied origins half credit including two missing forecasts."""
        f = Forecast("position", 1, 2, 3, 64, 1, "new", {(0, 1), (1, 2)}, {(2, 1)})
        empty = f._replace(first=set(), second=set())
        for item in (f, empty):
            self.assertEqual(Forecast.parse(item.row() + "\n"), item)
        tally = Tally()
        tally.see(f, {(0, 1), (1, 2), (2, 1)})
        tally.see(f, {(2, 1)})
        tally.see(empty, {(0, 1)})
        self.assertEqual(tally.row(), "3 1 1 1 50.0000 4 2 2 2")
