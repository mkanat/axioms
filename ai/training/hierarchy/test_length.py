"""Check length controls, the independent score calculation and fractional ties."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from fractions import Fraction

from ai.training.hierarchy.length import COUNTS, Credit, scores, tables
from ai.training.hierarchy.run import evaluate, placements, scramble_words


class LengthTests(unittest.TestCase):
    """Exercise every gap including both boundaries of the internal search."""

    def test_sizes(self) -> None:
        """A repeated symbol increases the token count alone."""
        rows = [["a", "a", "b"], ["x", "x", "x", "y"], ["a", "x", "e"]]
        data = dict(tables("test", rows))
        self.assertEqual(data["tokens"][0], [3, 3, 3])
        self.assertEqual(data["distinct"][0], [2, 2, 2])
        self.assertEqual(data["product"][0], [4, 4, 6])
        self.assertEqual(data["shared"][0], [2, 0, 1])
        a, b, c = data["normalized"][0]
        self.assertEqual(b, 0)
        self.assertEqual(Fraction(c, a), Fraction(2, 5))

    def test_exact_offsets(self) -> None:
        """Recover the original cumulative scores via exact-distance weights."""
        article = [list(line) for line in ["ab", "cac", "x", "db", "aac", "abc", "ed"]]
        data = dict(tables("test", article))
        for label, sets in (
            ("shared", list(map(set, article))),
            ("redistributed", scramble_words("test", article)),
        ):
            for counts in (COUNTS, (1, 0), (2, 9, 6, 3)):
                for i in range(1, len(sets) - 1):
                    gain, _, net = placements(
                        sets[i], sets[:i] + sets[i + 1 :], list(counts)
                    )
                    self.assertEqual(scores(data[label], i, counts), (gain, net))

    def test_ties(self) -> None:
        """Count credit against all other gaps, excluding self-comparisons."""
        for values in ([5, 5, 2, 2, 2], [-5, -3, -7], [1, 1, 1]):
            for i in range(len(values)):
                original = evaluate("test", values, i)
                alternative = Credit.measure(values, i)
                self.assertEqual(
                    (original.exact, original.pair),
                    tuple(map(float, alternative)),
                )
