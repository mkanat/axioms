# ruff: file-ignore[pytest-unittest-assertion]
"""Check the reassignment calculation by enumerating permutations."""

from __future__ import annotations

import unittest
from fractions import Fraction
from itertools import permutations

from ai.training.prose.opening.offsets import Row, tally, totals


class Offsets(unittest.TestCase):
    """Allow more than one placement, repeated proposals and tied starts."""

    def test_reassignment(self) -> None:
        """Compare the exact expectation with all twenty-four permutations."""
        rows = [
            Row(1, 0, (True, False, True)),
            Row(1, 1, (False, True, False)),
            Row(2, 0, (False, False, False)),
            Row(3, 2, (False, True, True)),
        ]
        scores = [
            sum(r.hits[h] for r, h in zip(rows, assignment, strict=True))
            for assignment in permutations(r.offset for r in rows)
        ]
        result = tally(rows)
        self.assertEqual(result.expected, Fraction(sum(scores), len(scores)))
        self.assertEqual((result.start, result.best, result.placed), (1, 2, 3))
        self.assertEqual((result.won, result.lost), (1, 0))
        self.assertEqual(totals([result, result]).expected, result.expected * 2)
