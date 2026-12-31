# ruff: file-ignore[pytest-unittest-assertion]
"""Check the recurrence screens on deliberately intersecting groups."""

from __future__ import annotations

import unittest

from ai.training.revisions.reuse.templates import Case, checks


class Screens(unittest.TestCase):
    """Keep a repeated expression distinct from a repeated surrounding pattern."""

    def test_duplicates(self) -> None:
        """A greedy choice is reproducible under permutation of the evidence."""
        first = (("a",), ("b",))
        second = (("c",), ("d",))
        third = (("e",), ("f",))
        cases = [
            Case(1, first, first, 1),
            Case(2, first, second, 1),
            Case(3, second, second, -1),
            Case(4, third, third, 0),
        ]
        reverse = cases[::-1]
        actual = list(checks("row", cases))
        self.assertEqual(actual, list(checks("row", reverse)))
        scores = {row[1]: row[2:] for row in actual}
        self.assertEqual(scores["unique_exchange"], (2, 0, 1, 1))
        self.assertEqual(scores["unique_frame"], (2, 1, 1, 0))
        self.assertEqual(scores["unique_both"], (1, 0, 1, 0))
        self.assertEqual(scores["one_exchange"][0], 3)
        self.assertEqual(scores["one_frame"][0], 3)
