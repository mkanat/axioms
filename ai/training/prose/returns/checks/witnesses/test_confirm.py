# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise mixed support and complete placements at a shared winning spelling."""

from __future__ import annotations

import unittest
from array import array

from ai.training.prose.returns.checks.direct import Pair
from ai.training.prose.returns.checks.witnesses.confirm import (
    SHARED,
    Choice,
    Member,
    Numbers,
    Voters,
    numbers,
)
from ai.training.prose.returns.checks.witnesses.evaluate import permissions


class Example:
    """Five paragraphs sharing the visible ending 9, 3, 4."""

    def __init__(self) -> None:
        """Give another supporter the same placement but an incompatible next word."""
        self.pages = memoryview(array("I", [0, 0, 1, 1, 1]))
        words = array("I", [0, 0])
        rows = array("I", [2])
        self.matches: dict[int, list[Pair]] = {}
        for y, after, h in ((11, 8, 0), (12, 8, 0), (7, 8, 0), (13, 99, 0), (14, 8, 1)):
            a = len(words)
            words.extend([y, 9, 3, 4, *([20] * h), y, after, 0])
            rows.append(len(words))
            self.matches[a + 3] = [
                Pair(3, a + 3, 0, a, 0, 0, 1, 1, h, 7 if y == 7 else 3)
            ]
        self.words = memoryview(words)
        self.rows = memoryview(rows)

    @staticmethod
    def prefix(i: int) -> tuple[int, ...]:
        """Return the one shared prompt up to the last visible token."""
        return (7, 9, 3, 4)[: i + 1]


class Counts(unittest.TestCase):
    """Separate article, spelling, identity and alignment evidence."""

    def test_placement(self) -> None:
        """The final key, wider placement and competing shift have distinct supports."""
        t = Example()
        voters = Voters(t, 3, tuple(t.matches), t.matches)
        winner = Choice(5, 2, 131, (7, 8, 0, 0, 0, 0))
        n = voters.count("position", winner)
        self.assertEqual(n, Numbers(2, 1, 2, 1, 2, 2, 1, 2))
        self.assertEqual(SHARED.unpack(voters.original(winner, n)), (3, 2, 2, 3, 3, 1))
        self.assertFalse(permissions("position", winner, n)["position_pages"])
        self.assertTrue(permissions("position", winner, n)["position_different"])

    def test_identity(self) -> None:
        """An unmarked identity can support a spelling without a second marked page."""
        t = Example()
        voters = Voters(t, 3, tuple(t.matches), t.matches)
        winner = Choice(5, 3, 3, (7, 8, 0, 0, 0, 0))
        n = voters.count("written", winner)
        self.assertEqual(n, Numbers(3, 2, 2, 1, 2, 3, 2, 3))
        allowed = permissions("written", winner, n)
        self.assertTrue(allowed["written_pages"])
        self.assertTrue(allowed["written_named_both"])
        self.assertFalse(allowed["written_both"])
        self.assertFalse(allowed["written_any_both"])
        with self.assertRaisesRegex(ValueError, "Support mismatch"):
            voters.count("written", winner._replace(count=2))

    def test_complete_y(self) -> None:
        """Differences in the end of Y still count when the reply is clipped."""
        a = Member(1, (8, 11), marked=True)
        b = Member(2, (8, 11), marked=True)
        c = Member(1, (8, 12), marked=True)
        self.assertEqual(numbers([a, b]).crosses(), 1)
        self.assertEqual(numbers([a, c]).crosses(), 2)
        n = numbers([a, b, c])
        self.assertEqual(n.crosses(), 3)
        decision = permissions("written", Choice(1, 3, 2, (7, 8, 0, 0, 0, 0)), n)
        self.assertTrue(decision["written_any_both"])
        self.assertFalse(decision["written_both"])
