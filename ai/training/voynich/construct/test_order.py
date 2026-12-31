"""Check exact ranks and directed excess on small multisets."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import pairwise, permutations
from math import factorial
from typing import TYPE_CHECKING

from .columns import Column, Roles, part
from .data import END, START, Text
from .order import Rank, histogram, questions, rank

if TYPE_CHECKING:
    from .data import Edge, Rows


class OrderTests(unittest.TestCase):
    """Test both the rule and the evaluation, including duplicates."""

    def test_column(self) -> None:
        """Compare the denominator against actual rearrangements of each line."""
        rows: Rows = [
            ("bb",),
            ("b", "b"),
            ("ab", "ba", "bc", "ab", "ab"),
            ("cc", "aa", "b"),
        ]
        for width in (0, 1, 2):
            for d in (1, 2, 3):
                expected: Counter[Edge] = Counter()
                column = Column(rows, width, d)
                for row in rows:
                    n = len(row)
                    for p in permutations(row):
                        seq = (START, *p, END) if d == 1 else p
                        expected.update(
                            (part(x, -width), part(y, width))
                            for x, y in zip(seq[:-d], seq[d:], strict=True)
                        )
                    for nways in expected.values():
                        self.assertGreater(nways, 0)
                    for key in expected:
                        self.assertGreaterEqual(column.expected[key], 0)
                    single = Column([row], width, d)
                    self.assertEqual(
                        {k: Fraction(v, factorial(n)) for k, v in expected.items()},
                        {
                            k: Fraction(v, single.unit)
                            for k, v in single.expected.items()
                        },
                    )
                    expected.clear()

    def test_distribution(self) -> None:
        """Literal full enumeration with arbitrary positive and negative votes."""
        for n in range(1, 8):
            edges = [
                [(i * 3 + j * 2 + i * j) % 5 - 2 for j in range(n + 1)]
                for i in range(n + 1)
            ]
            slots = [[(i * j + 2 * j - 3) % 3 - 1 for j in range(n)] for i in range(n)]
            expected = Counter(
                sum(edges[x][y] for x, y in pairwise((n, *p, n)))
                + sum(slots[i][w] for i, w in enumerate(p))
                for p in permutations(range(n))
            )
            self.assertEqual(histogram(edges, slots), expected)

    def test_duplicates(self) -> None:
        """The same bag must have one score distribution at every presentation order."""
        training: Rows = [("ab", "a", "ab", "b"), ("ab", "c", "ab", "a", "b")]
        text = Text(training)
        roles = Roles(training)
        row = ("c", "ab", "a", "ab", "b")
        for cut in (0, 1):
            given = row[cut : len(row) - cut]
            observed = list(questions(text, roles, row, cut))
            for method, edges, slots in observed:
                scores: dict[tuple[str, ...], int] = {}
                n = len(given)
                for order in permutations(range(n)):
                    s = sum(edges[i][j] for i, j in pairwise((n, *order, n))) + sum(
                        slots[i][w] for i, w in enumerate(order)
                    )
                    output = tuple(given[w] for w in order)
                    self.assertEqual(scores.setdefault(output, s), s)
                actual = scores[given]
                self.assertEqual(
                    rank(given, edges, slots),
                    Rank(
                        sum(v < actual for v in scores.values()),
                        sum(v == actual for v in scores.values()),
                        sum(v > actual for v in scores.values()),
                    ),
                    method,
                )
