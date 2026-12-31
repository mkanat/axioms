# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small trees with earlier changes, short End, dead branches and actual duplicates."""

from __future__ import annotations

import unittest
from itertools import product
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.paths.run import (
    Draft,
    explore,
    extend,
    upper_bound,
)

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.offers import Words

A = (1, 2, 3, 4, 5, 6)
B = (7, 8, 9, 10, 11, 12)
C = (13, 14, 15, 16, 17, 18)
D = (19, 20, 21, 22, 23, 24)
END = (0,)


class Paths(unittest.TestCase):
    """Check a known solution for every kind of change in the first decision."""

    def test_earlier(self) -> None:
        """Only a choice one step before the repeated six permits a complete reply."""
        data: dict[Words, tuple[Words, ...]] = {
            (): (A,),
            A: (B, C, C),
            A + B: (A,),
            A + C: (D,),
            A + C + D: (END,),
        }
        t = explore(data.__getitem__)
        self.assertEqual(t.visited, 5)
        original = Draft("End", A + B + A)
        bounds = upper_bound(t, original, original, original)
        self.assertEqual(bounds["at_repeat"]["blocked_only"], 1)
        self.assertEqual(bounds["at_repeat"]["finish"], 0)
        self.assertEqual(bounds["one_earlier"]["same"], 1)

    def test_delayed_repeat(self) -> None:
        """The first nonrepeating alternative may lead straight into a repeat."""
        data: dict[Words, tuple[Words, ...]] = {
            (): (A,),
            A: (A, C, D),
            A + C: (C,),
            A + D: (END,),
        }
        t = explore(data.__getitem__)
        original = Draft("End", A + A)
        greedy = Draft("End", A + C + C)
        counts = upper_bound(t, original, original, greedy)["at_repeat"]
        self.assertEqual(counts["same"], 1)
        self.assertEqual(counts["never_finish"], 0)
        with self.assertRaisesRegex(ValueError, "Never"):
            t.verify(original, original, original)

    def test_endings(self) -> None:
        """The only nonrepeating reply can be shorter unless the very first step changes."""
        data: dict[Words, tuple[Words, ...]] = {
            (): (A, B),
            A: (A, END),
            B: (C,),
            B + C: (END,),
        }
        t = explore(data.__getitem__)
        original = Draft("End", A + A)
        bounds = upper_bound(t, original, original, Draft("End", A))
        self.assertEqual(bounds["after_six"]["earlier_end_only"], 1)
        self.assertEqual(bounds["one_earlier"]["long"], 0)
        self.assertEqual(bounds["from_start"]["long"], 1)

    def test_abstain(self) -> None:
        """A silent leaf differs from a proposed End."""
        self.assertFalse(extend(A, ()).complete())
        self.assertTrue(extend(A, END).complete())

    def test_complete_binary_tree(self) -> None:
        """Compare a fully expanded tree against direct enumeration of every draft."""

        def offer(words: Words) -> tuple[Words, ...]:
            start = 2 * len(words) + 1
            return tuple(tuple(range(x, x + 6)) for x in (start, start + 6))

        t = explore(offer)
        self.assertEqual(t.visited, 63)
        blocks = [offer(tuple(range(6 * k))) for k in range(6)]
        expected = {
            Draft("limit", tuple(w for block in x for w in block))
            for x in product(*blocks)
        }
        self.assertEqual(t.stops, expected)
