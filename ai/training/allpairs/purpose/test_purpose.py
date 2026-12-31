"""Checks for disjoint comparisons and missing or ambiguous answers."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from unittest import TestCase

from .check import FREQUENCY, VOTE, record
from .opportunity import match
from .route import ABSTAIN, select, triples, variants


class PurposeTest(TestCase):
    """Check choice and answer controls separately."""

    def test_order(self) -> None:
        """Alternate orientation and omit both self comparisons."""
        self.assertEqual(
            list(triples([(0, 1), (2, 3)], 4)), [(2, 3), (7, 6), (8, 9), (13, 12)]
        )

    def test_alignment(self) -> None:
        """Both tied winners and nonpositive leaders abstain."""
        rows = [[1, 1, -1], [0, -1, 1]]
        self.assertEqual(select([1, 0], rows), ABSTAIN)
        self.assertEqual(select([1, 1], rows), 0)
        self.assertEqual(select([1, 1], rows, 0), ABSTAIN)
        self.assertEqual(select([0, 0], rows), ABSTAIN)
        self.assertEqual(select([-1, 1], rows), 2)

    def test_changes(self) -> None:
        """An abstention can improve on vote without reversing a decision."""
        pred = [0] * (FREQUENCY + 2)
        pred[VOTE] = -1
        pred[0] = 1
        rows = [[0] * 7 for _ in pred]
        record(rows, 1, pred)
        self.assertEqual(rows[ABSTAIN], [0, 1, 0, 1, 0, 0, 0])
        self.assertEqual(rows[0], [1, 0, 0, 1, 0, 1, 0])
        self.assertEqual(rows[VOTE], [0, 0, 1, 0, 0, 0, 0])

    def test_controls(self) -> None:
        """Reversing answers reverses a clean binary strict preference."""
        tests = dict(variants(0, [1] * 64, [[1, -1]] * 64))
        self.assertEqual(tests["route"], 0)
        self.assertEqual(tests["swap"], 1)
        self.assertEqual(tests["omit"], ABSTAIN)
        self.assertEqual(tests["majority"], VOTE - 1)

    def test_mask(self) -> None:
        """Keep each active question set with its original multiplicity."""
        masks = [bytes([1, 0]), bytes([0, 1])] * 3
        self.assertEqual(match(list(range(6)), [2, 4, 5], masks), [0, 1, 2])
