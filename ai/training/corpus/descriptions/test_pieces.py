# ruff: file-ignore[pytest-unittest-assertion]
"""Compare both minimum-span calculations with every legal set of positions."""

from __future__ import annotations

import itertools
import unittest
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.pieces import Span, cover, ordered

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[str, ...]


def rows(bound: int) -> Iterator[Words]:
    """Include blank rows, repeated tokens and reversals."""
    for n in range(bound + 1):
        yield from itertools.product("ab", repeat=n)


def brute(a: Words, b: Words) -> tuple[int | None, int | None]:
    """Take the least number of separate runs over every assignment."""
    if not b:
        return 0, 0
    possible = [[i for i, x in enumerate(a) if x == y] for y in b]
    all_counts: list[int] = []
    monotone: list[int] = []
    for picked in itertools.product(*possible):
        cost = 1 + sum(i + 1 != j for i, j in itertools.pairwise(picked))
        all_counts.append(cost)
        if all(i < j for i, j in itertools.pairwise(picked)):
            monotone.append(cost)
    return min(all_counts, default=None), min(monotone, default=None)


class Placement(unittest.TestCase):
    """Exhaustively compare counts and the witness positions."""

    def test_minima(self) -> None:
        """Use all 1,953 short input pairs."""
        for a in rows(5):
            for b in rows(4):
                spans = cover(a, b)
                expected, ordered_expected = brute(a, b)
                self.assertEqual(ordered(a, b), ordered_expected)
                if spans is None:
                    self.assertIsNone(expected)
                else:
                    self.assertEqual(len(spans), expected)
                    self.assertEqual(
                        tuple(w for q in spans for w in a[q.start : q.stop]), b
                    )

    def test_distinct(self) -> None:
        """Moving a Collection can reduce the number of spans."""
        a, b = tuple("axbxcab"), tuple("abc")
        self.assertEqual(cover(a, b), [Span(5, 7), Span(4, 5)])
        self.assertEqual(ordered(a, b), 3)
        c, d = tuple("aba"), tuple("aab")
        self.assertIsNone(ordered(c, d))
        self.assertEqual(cover(c, d), [Span(0, 1), Span(0, 2)])
