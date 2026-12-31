# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Verify that removing a word preserves distances while changing usable support."""

from __future__ import annotations

import unittest

from ai.training.prose.joint.check.constraint import (
    Aligned,
    Effect,
    Vote,
    compare,
    distances,
)
from ai.training.prose.joint.check.orders import Query
from ai.training.prose.joint.check.replay import Offer, Record


class Constraint(unittest.TestCase):
    """Exercise lost permission to use a word and a change in the winning word."""

    q = Query(0, 1, 4, (1, 2, 3, 4, 5), 0, Record(10, 1, 2, 17, 1, 2), Record())
    terminal = Offer(10, "", frozenset({1, 3}), frozenset())
    other = Offer(20, "8", frozenset({1, 5}), frozenset())

    def test_gate(self) -> None:
        """Remove a necessary earlier agreement from a unique supporting row."""
        q = self.q._replace(ordinary=Record(10, 1, 1, 17, 0, 1))
        aligned = Aligned(q, [self.terminal])
        selected = aligned.hide(3)
        self.assertEqual(selected, Vote(3, 1, 0, Record(10, 1, 1, 9, 0, 1)))
        self.assertEqual(compare(q, [selected], 7, 0), Effect(1, 0, 0, 1, 0, 1, 0))
        self.assertEqual(compare(q, [selected], 7, 7), Effect(1, 0, 0, 1, 0, 0, 1))

    def test_rival(self) -> None:
        """A different Mass can still reach the original rank when one word vanishes."""
        aligned = Aligned(self.q, [self.terminal, self.other])
        self.assertEqual(distances(self.q), (2, 3, 5))
        self.assertEqual(aligned.hide(2).ballot, self.q.ordinary)
        self.assertEqual(aligned.hide(3), Vote(3, 1, 8, Record(20, 1, 1, 17, 0, 1)))
        self.assertEqual(aligned.hide(5), Vote(5, 0, 0, Record(10, 1, 1, 17, 0, 1)))
        self.assertEqual(aligned.hide(0), Vote(0, 1, 0, Record(10, 1, 2, 9, 1, 2)))
        self.assertEqual(
            aligned.hide(3).labels(self.q), ["each", "farther", "after_X", "supported"]
        )
        self.assertEqual(
            aligned.hide(5).labels(self.q),
            ["each", "farther", "before_X", "unsupported"],
        )
        self.assertEqual(
            compare(self.q, [aligned.hide(j) for j in (2, 3, 5)], 7, 0),
            Effect(3, 2, 1, 0, 0, 2, 2),
        )

    def test_invalid(self) -> None:
        """Do not allow a training row with a match longer than W."""
        bad = self.terminal._replace(matches=frozenset({1, 2}))
        with self.assertRaises(ValueError):
            Aligned(self.q, [bad, self.other])
