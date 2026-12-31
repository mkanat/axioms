# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Verify when a full ending forces equal smaller and nearest decisions."""

from __future__ import annotations

import unittest

from ai.training.prose.joint.check.agreement import propose
from ai.training.prose.joint.check.constraint import Vote
from ai.training.prose.joint.check.replay import CHOICES, Record


class Agreement(unittest.TestCase):
    """Keep the nearest vote sensitive to loss of a full ending."""

    full = Vote(0, 1, 0, Record(18, 1, 1, 18, 0, 1))
    partial = Vote(0, 1, 0, Record(18, 1, 1, 9, 0, 1))

    @staticmethod
    def row(rank: int, nearest: int) -> dict[str, int]:
        """Include a terminal choice and an optional disagreeing nearest vote."""
        return {
            **{f"vote_{k}": 0 for k in CHOICES},
            "W": 2,
            "rank": rank,
            "one": 4,
            "policy_primary": 0,
            "keep_joint": 0,
            "raw_joint": 0,
            "vote_nearest": nearest,
        }

    def test_full(self) -> None:
        """A complete match can occur at the winner or at a different site."""
        self.assertEqual(propose(self.row(26, 0), self.full)[0], "winner")
        self.assertEqual(propose(self.row(25, 0), self.full)[0], "other")
        with self.assertRaises(ValueError):
            propose(self.row(25, 6), self.full)

    def test_partial(self) -> None:
        """A partial ending allows other decisions by the same methods."""
        label, choices = propose(self.row(25, 6), self.partial)
        self.assertEqual(label, "absent")
        self.assertEqual(choices["with_nearest"], 4)
        self.assertEqual(choices["with_priority"], 0)
        with self.assertRaises(ValueError):
            propose(self.row(26, 0), self.partial)
