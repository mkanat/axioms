"""Cross-check the diagnostic counts with literal word rearrangements."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from itertools import permutations
from typing import TYPE_CHECKING

from .data import Locus, Text, windows
from .score import Task, order_expect, window_expect

if TYPE_CHECKING:
    from .data import Rows


class TestControls(unittest.TestCase):
    """Keep both held inventories and repeated occurrences in the denominator."""

    def test_words(self) -> None:
        """A one-character control must not act as a doubled character."""
        rows: Rows = [("a",), ("b", "b"), tuple("acdab")]
        fixed = order_expect(
            rows, {"aa", "a", "bb", "acdab", "adacb"}, letters=True, fixed=True
        )
        self.assertEqual(
            fixed, {"aa": 0, "a": 1, "bb": 1, "acdab": 1 / 6, "adacb": 1 / 6}
        )

    def test_expected(self) -> None:
        """Enumerate the complete permutation space with and without fixed ends."""
        for word in ("a", "ab", "bca", "aabb", "bcabd", "ababac"):
            row = tuple(word)
            for fixed in (True, False):
                possibilities = [
                    p
                    for p in permutations(row)
                    if not fixed or (p[0] == row[0] and p[-1] == row[-1])
                ]
                for k in (2, 3):
                    literal = Counter(
                        " ".join(w) for p in possibilities for w in windows(p, k)
                    )
                    result = window_expect([row], k, fixed=fixed)
                    self.assertEqual(literal.keys(), result.keys())
                    for item, n in literal.items():
                        self.assertAlmostEqual(result[item], n / len(possibilities))

    def test_reject(self) -> None:
        """Forbid copies, even ones buried in longer source rows."""
        source = Text([tuple("abcd")])
        test = [Locus("row", "f", "q", clear=True, line=tuple("abcacac"))]
        with self.assertRaises(ValueError):
            Task(source, test, "triple", {"a b c"})
        task = Task(source, test, "pair", {"a c"})
        self.assertEqual(task.targets["a c"], 2)
        self.assertEqual(task.targets["c a"], 2)
        with self.assertRaises(ValueError):
            list(task.result("copy", ["a c", "a c"]))
