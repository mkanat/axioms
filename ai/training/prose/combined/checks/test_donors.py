# ruff: file-ignore[pytest-unittest-assertion]
"""Keep article selection independent of whether an answer was eligible or correct."""

from __future__ import annotations

import unittest

from ai.training.prose.combined.checks.donors import Selection


class Accounting(unittest.TestCase):
    """Try a previously used donor first, then an unclaimed pair."""

    def test_distinct(self) -> None:
        """An ineligible proposal reserves both articles, a skipped one reserves neither."""
        current = Selection()
        proposals = (
            (0, 1, 4, 0),
            (0, 2, 7, 1),
            (1, 1, 6, 1),
            (1, 2, 8, 1),
            (1, 2, 9, 1),
        )
        for a, b, size, hit in proposals:
            current.add(
                (a,), (b,), {"available": str(size), "exact": str(hit)}, distinct=True
            )
        self.assertEqual(current.totals(), (5, 4, 4, 4, 3, 2, 4, 2, 1, 1))
        self.assertEqual(current.used_left, {(0,), (1,)})
        self.assertEqual(current.used_right, {(1,), (2,)})
