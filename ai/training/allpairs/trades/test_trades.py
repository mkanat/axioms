"""Small positive and negative controls independent of the training files."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import product
from unittest import TestCase

from ai.training.allpairs.trades.search import candidates, opposite_pairs
from ai.training.allpairs.trades.verify import absolute, check, flip, relative


class TestTrades(TestCase):
    """Separate failure to propose a trade from failure to certify one."""

    def test_find_both_orientations(self) -> None:
        """A gapped frame with both parities must offer both directions."""
        sites = (0, 2, 3, 4)
        rows: set[tuple[str, ...]] = {
            (a, "x", b, c, d) for a, b, c, d in product("01", repeat=4)
        }
        both = list(candidates(rows, sites))
        self.assertEqual(len(both), 2)
        for before, after in both:
            self.assertEqual(list(candidates(set(before), sites)), [(before, after)])
            self.assertFalse(list(candidates(set(before[1:]), sites)))
            self.assertCountEqual(flip(before, 0), after)
            check(before, after, 3)
            self.assertNotEqual(absolute(before, 4), absolute(after, 4))
            self.assertNotEqual(relative(before, 4), relative(after, 4))
            with self.assertRaises(ValueError):
                check(before, (*after[1:], tuple("abcdx")), 3)

    def test_translated_pair(self) -> None:
        """Opposite changes on translated axes cancel at the next order."""
        a = tuple(map(tuple, ("000", "011", "101", "110")))
        b = flip(a, 0)
        c = tuple(("x", *r) for r in b)
        d = tuple(("x", *r) for r in a)
        self.assertEqual(opposite_pairs([(a, b), (c, d)]), 1)
        self.assertEqual(opposite_pairs([(a, b), (d, c)]), 0)
        self.assertEqual(relative(a + c, 3), relative(b + d, 3))
        self.assertNotEqual(absolute(a + c, 3), absolute(b + d, 3))

    def test_variable_suffix(self) -> None:
        """A suffix can be one variable even when it changes length."""
        before = tuple(map(tuple, ("ab.", "ac??", "db??", "dc.")))
        after = flip(before, 0)
        check(before, after, 2)
        self.assertNotEqual(relative(before, 3), relative(after, 3))

    def test_distinct_notions(self) -> None:
        """Translated patterns can match while absolute positions differ."""
        left = tuple(map(tuple, ("aab", "bba")))
        right = tuple(map(tuple, ("abb", "baa")))
        self.assertEqual(relative(left, 2), relative(right, 2))
        self.assertNotEqual(absolute(left, 2), absolute(right, 2))
