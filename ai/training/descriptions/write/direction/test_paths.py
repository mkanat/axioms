# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify the shortest handoff count and the separate decision to stop."""

from __future__ import annotations

import unittest
from itertools import pairwise, product

from ai.training.descriptions.write.direction.paths import Run, fewest, prove


class TestHandoffs(unittest.TestCase):
    """Keep possible and elected witnesses distinct."""

    def test_count(self) -> None:
        """Enumerate every supporter choice for small sets and compare the minimum."""
        options = ((1,), (2,), (1, 2))
        for n in range(2, 7):
            for row in product(options, repeat=n):
                truth = min(
                    1 + sum(a != b for a, b in pairwise(choices))
                    for choices in product(*row)
                )
                found = fewest(row)
                self.assertEqual(len(found.runs), truth)
                for segment in found.runs:
                    for i in range(segment.first, segment.stop):
                        self.assertIn(segment.contributor, row[i])

    def test_end(self) -> None:
        """A necessary change only at the last position should be recorded separately."""
        trail = fewest(((1, 2), (2, 3), (1, 3), (4,)))
        self.assertTrue(trail.closing())
        self.assertEqual(trail.length(), 2)
        self.assertEqual(trail.runs, (Run(0, 2, 2), Run(2, 3, 1), Run(3, 4, 4)))

    def test_pair(self) -> None:
        """The first contributor also decides the second column on a tie."""
        names = {
            8: ("soft", "warm", "song"),
            4: ("soft", "high", "tone"),
            5: ("clear", "warm", "tone"),
            2: ("new", "warm", "tone"),
        }
        written = ("soft", "warm", "tone")
        trace = prove(names, written, "open_left_raw")
        self.assertEqual(trace.runs, (Run(0, 2, 8), Run(2, 4, 5)))
        self.assertFalse(trace.closing())
        mirror = {k: v[::-1] for k, v in names.items()}
        self.assertEqual(trace, prove(mirror, written[::-1], "open_right_raw"))
        with self.assertRaises(ValueError):
            prove(names, ("soft", "high", "tone"), "open_left_raw")

    def test_columns(self) -> None:
        """The two-origin vote can place two previously unpaired neighbors together."""
        names = {
            3: ("blue", "warm", "sun"),
            1: ("blue", "old", "sea"),
            7: ("black", "white", "sea"),
            5: ("gray", "white", "dawn"),
        }
        written = ("blue", "white", "sea")
        trace = prove(names, written, "parallel_raw")
        self.assertEqual(trace.runs, (Run(0, 1, 3), Run(1, 4, 7)))
        with self.assertRaises(ValueError):
            prove(names, written, "open_left_raw")
        with self.assertRaises(ValueError):
            prove(names, ("blue", "white"), "parallel_raw")

    def test_familiar(self) -> None:
        """One complete source violates the unseen-answer condition."""
        with self.assertRaises(ValueError):
            prove({1: ("first", "last")}, ("first", "last"), "parallel_raw")
