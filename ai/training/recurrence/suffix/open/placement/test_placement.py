"""Use toy openings to check the event denominator and timing controls."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import unittest
from array import array
from itertools import product

from ai.training.recurrence.suffix.open.placement.score import (
    Comparison,
    Event,
    Panel,
    Table,
    Training,
    opportunities,
)
from ai.training.recurrence.suffix.open.score import parse

TRAIN = Training(
    memoryview(array("I", [2, 12])),
    memoryview(array("I", [0, 0, 1, 2, 7, 4, 1, 2, 5, 6, 7, 0])),
    8,
)
ROW = (9, 8, 7, 4, 9, 8, 5, 6, 7)


class Placement(unittest.TestCase):
    """Compare the event scan to a direct search from each possible cut."""

    def test_events(self) -> None:
        """Enumerate all short binary leads, including repeated overlapping returns."""
        widths = (1, 2, 3, 4, 5)
        for row in product((1, 2), repeat=10):
            direct = set()
            for q in range(1, len(row) - 5):
                for w in widths:
                    for h in range(7 - w):
                        if w < q and row[:w] == row[q + h : q + h + w]:
                            direct.add((Event(5, q + h, w), q))
            seen = {(e, q) for e, cuts in opportunities(5, row, widths) for q in cuts}
            self.assertEqual(seen, direct)

    def test_hit(self) -> None:
        """Separate a correct location from a wrong word elsewhere in the reply."""
        c = parse("2 4 0 4 2 1 1 1 4 9 8 5 6 7")
        if not c:
            self.fail("Missing activation")
        d = Comparison.make(TRAIN, 0, 3, (*ROW[:-1], 11), c)
        self.assertEqual(d.places, (False, True, False, False, False))
        self.assertEqual(d.alternate, (4, 1, 2, 5, 6, 7))
        v = Table()
        v.add(d)
        self.assertEqual(v.values(), (1, 1, 0, 1, 0, 0, 0, 4, 1, 0, 1, 1, 0, 0, 0))

    def test_repeated(self) -> None:
        """Wrap to zero for the timing control and count two matching locations."""
        c = parse("2 4 0 4 1 4 1 1 4 5 6 7 9 8")
        if not c:
            self.fail("Missing activation")
        d = Comparison.make(TRAIN, 0, 3, (9, 8, 7, 9, 8, 2, 3, 9, 8), c)
        v = Table()
        v.add(d)
        self.assertEqual(v.values(), (1, 1, 0, 1, 1, 1, 1, 4, 0, 0, 0, 0, 0, 0, 0))

    def test_partial(self) -> None:
        """A clipped first activation excludes this event from the first-cut tally."""
        first = parse("2 4 0 4 1 5 1 1 4 4 4 4 4 9")
        later = parse("2 4 0 4 1 4 1 1 4 4 4 4 9 8")
        if not first or not later:
            self.fail("Missing activation")
        text = (9, 8, 7, 4, 4, 4, 4, 4, 9, 8)
        panel = Panel()
        panel.observe(TRAIN, 0, 3, text, first)
        panel.observe(TRAIN, 0, 4, text, later)
        self.assertEqual(panel.offered, {Event(0, 8, 2)})
        self.assertEqual(panel.recovered, panel.offered)
        self.assertFalse(panel.first)
