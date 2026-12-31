# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the units of comparison in the article and placement tests."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.descriptions.meaning.reserve import Book, Results

from ai.training.descriptions.meaning.audit import summary
from ai.training.descriptions.meaning.reserve import (
    Report,
    paired,
    questions,
    score,
    strict_pair,
)


def occurrences(k: int, n: int) -> Report:
    """Construct distinct exposures with a single arrangement."""
    observed = tuple(n * (i == k) for i in range(16))
    return Report(n, 0, 10, 20, n, n, n, observed, (30, 27, 7), strict=True)


class TestReserve(unittest.TestCase):
    """Keep alternate articles and alternate origins distinct."""

    def test_independence(self) -> None:
        """An article with several alignments counts once toward individual totals."""
        key = (1, 0, 0, 2, 0, 0)
        rows: list[tuple[int, ...]] = [
            (*key, 0, 1, 8),
            (*key, 0, 2, 8),
            (*key, 1, 1, 9),
            (*key, 1, 3, 9),
            (*key, 2, 3, 9),
        ]
        self.assertEqual(summary(rows), (3, 3, 2, 9, 2, 2))

    def test_different(self) -> None:
        """Find common three-letter runs across word boundaries."""
        self.assertTrue(strict_pair("junior", "younger"))
        self.assertFalse(strict_pair("king", "thinking"))
        self.assertFalse(strict_pair("red", "crimson"))

    def test_reflection(self) -> None:
        """Check the orientation and matched reassignment denominators."""
        a = ((1,), (2,))
        b = ((3,), (4,))
        c = ((5, 6), (7,))
        book: Book = {a: (4, 3, 2, 5), b: (5, 4, 3, 1), c: (4, 3, 2, 5)}
        r: Results = {a: occurrences(5, 2), b: occurrences(5, 3), c: occurrences(13, 4)}
        row = score("test", "all", book, r)
        self.assertEqual(row["rotation_n"], 2)
        self.assertEqual(row["actual"], 1)
        self.assertEqual(row["expected_articles"], "3.00000")
        self.assertEqual(row["opposite_x_articles"], 3)
        self.assertEqual(row["opposite_y_articles"], 4)

    def test_disagreement(self) -> None:
        """Ask one question per known source and target width."""
        a = ((1,), (2,))
        b = ((1,), (4,))
        left: Book = {a: (4, 3, 2, 5)}
        right: Book = {b: (5, 4, 3, 1)}
        outcomes: Results = {a: occurrences(5, 2), b: occurrences(1, 0)}
        with self.assertRaises(ValueError):
            questions({**left, **right}, 0)
        row = paired("control", left, right, 0, outcomes)[0]
        self.assertEqual(row["cases"], 1)
        self.assertEqual(row["present_gain"], 1)
        self.assertEqual(row["same_ours"], 2)
        self.assertFalse(paired("other", left, right, 1, outcomes))
