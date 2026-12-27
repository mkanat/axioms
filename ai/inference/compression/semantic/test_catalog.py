"""Round-trip checks for packed decisions, rankings with cycles and exact scores."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.
from __future__ import annotations

from itertools import combinations, product
from math import comb, factorial
from struct import pack
from unittest import TestCase

from ai.inference.compression.semantic.catalog import (
    Choices,
    Scores,
    compile_choices,
    compile_scores,
)


class CatalogTests(TestCase):
    """Check actual deployed queries, including reversed presentations."""

    def test_all_five_item_outputs(self) -> None:
        """Both codecs should cover every possible assignment, including cycles."""
        n = 5
        rows = list(product((True, False), repeat=comb(n, 2)))
        result = compile_choices(n, rows)
        self.assertEqual(result.transitive, factorial(n))
        self.assertEqual(result.blob, result.packed)
        for blob in (result.packed, result.ordered):
            table = Choices(blob)
            for user, row in enumerate(rows):
                for (left, right), won in zip(
                    combinations(range(n), 2), row, strict=True
                ):
                    winner = left if won else right
                    self.assertEqual(table.pick(user, left, right), winner)
                    self.assertEqual(table.pick(user, right, left), winner)

    def test_corrections(self) -> None:
        """Preserve a directed three-cycle despite the dominant sorted order."""
        n = 257
        straight = [True] * comb(n, 2)
        cycle = straight.copy()
        cycle[1] = False  # 0 beats 1, 1 beats 2, 2 beats 0.
        result = compile_choices(n, [straight, cycle, straight, cycle])
        self.assertEqual(result.transitive, 2)
        self.assertEqual(result.exceptions, 2)
        self.assertEqual(result.blob, result.ordered)
        table = Choices(result.blob)
        self.assertEqual(table.pick(1, 0, 1), 0)
        self.assertEqual(table.pick(1, 1, 2), 1)
        self.assertEqual(table.pick(1, 0, 2), 2)
        self.assertEqual(table.pick(0, 0, 2), 0)
        self.assertEqual(table.pick(0, 256, 255), 255)
        self.assertEqual(table.pick(3, 0, 2), 2)

    def test_rejection(self) -> None:
        """Reject incomplete data, damaged bytes and queries outside the catalog."""
        with self.assertRaises(ValueError):
            compile_choices(4, [[True]])
        with self.assertRaises(ValueError):
            compile_choices(2, [])
        blob = compile_choices(2, [[False]]).blob
        with self.assertRaises(ValueError):
            Choices(blob[:-1])
        with self.assertRaises(ValueError):
            Scores(blob)
        table = Choices(blob)
        with self.assertRaises(ValueError):
            table.pick(0, 1, 1)
        with self.assertRaises(IndexError):
            table.pick(-1, 0, 1)
        with self.assertRaises(IndexError):
            table.pick(0, 1, 2)

    def test_exact_margins(self) -> None:
        """Include signed zero and two differences at ties between binary32 values."""
        table = Scores(compile_scores(5, [[-0.0, 0.0, 1.0, -(2**-24), -3 * 2**-24]]))
        self.assertEqual(pack("<f", table.logit(0, 0, 1)), pack("<f", -0.0))
        self.assertEqual(table.logit(0, 2, 3), 1.0)
        self.assertEqual(table.logit(0, 2, 4), 1.0 + 2**-22)
        for bad in (float("nan"), float("inf"), 1.0 + 2**-24, 2.0**128):
            with self.assertRaises(ValueError):
                compile_scores(2, [[1.0, bad]])
        with self.assertRaises(ValueError):
            compile_scores(2, [[2.0**127, -(2.0**127)]])
