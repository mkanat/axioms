"""Verify the number of choices comparison directly on small lists."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from statistics import mean

from ai.training.seeded.choices import Standing, standings
from ai.training.seeded.follow import against_one, choose


class TestChoices(unittest.TestCase):
    """All small draws can be counted by actually presenting each possible list."""

    def test_offered(self) -> None:
        """Check every list size with zero to three rivals above, below and tied."""
        for ahead, low, ties in product(range(4), repeat=3):
            rivals = [1] * ahead + [-1] * low + [0] * ties
            rank = Standing(len(rivals) + 1, low, ties + 1, supported=True)
            for k in range(1, rank.total + 1):
                credit = mean(
                    Fraction(int(1 not in group), 1 + group.count(0))
                    for group in combinations(rivals, k - 1)
                )
                self.assertEqual(rank.offered(k), credit)
            with self.assertRaises(ValueError):
                rank.offered(rank.total + 1)

    def test_repeated_targets(self) -> None:
        """Match the existing pair and open scores with different frequencies."""
        counts = Counter(x=128, y=200, z=149, u=400, v=433)
        scores = {"x": Fraction(1, 3), "z": Fraction(1, 3), "u": Fraction(1, 2)}
        gold = Counter(x=2, y=1, u=4, v=2)
        ranks = standings(set(counts), counts, scores, gold)
        self.assertEqual(ranks["all"].total(), gold.total())
        self.assertEqual(ranks["band"].total(), gold.total())
        matched = sum((r.offered(2) * n for r, n in ranks["band"].items()), Fraction())
        self.assertEqual(matched, against_one(scores, counts, set(counts), gold))
        for k in range(1, len(counts) + 1):
            points = sum(
                (r.open_credit(k) * n for r, n in ranks["all"].items()), Fraction()
            )
            self.assertEqual(
                points, sum(gold[w] * v for w, v in choose(scores, k).items())
            )

    def test_unsupported(self) -> None:
        """No observation ties a forced choice and gives zero open credit."""
        rank = Standing(8, 0, 8, supported=False)
        self.assertEqual(rank.offered(4), Fraction(1, 4))
        self.assertEqual(rank.open_credit(5), 0)
        with self.assertRaises(ValueError):
            standings({"x"}, Counter(x=1), {}, Counter(y=1))
