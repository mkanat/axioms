# ruff: file-ignore[pytest-unittest-assertion]
"""Check every optional boundary and editing position in the six-token horizon."""

from __future__ import annotations

import unittest
from itertools import product

from ai.training.prose.opening.endings.proposals import NAMES, edit, options, ordinary
from ai.training.prose.opening.endings.score import Count, type_of_end


def ending(n: int, start: int) -> tuple[int, ...]:
    """Give n ordinary Masses and an optional End."""
    return tuple(range(start, start + n)) + ((0,) if n < 6 else ())


class Stops(unittest.TestCase):
    """Treat an inserted X as a Collection and End as a physical position."""

    def test_edit(self) -> None:
        """Exercise before, at and beyond an earlier End, and a partial X."""
        a = (5, 6, 0)
        x = (7, 8)
        self.assertEqual(edit(a, x, 0), (7, 8, 5, 6, 0))
        self.assertEqual(edit(a, x, 2), (5, 6, 7, 8, 0))
        self.assertEqual(edit(a, x, 3), a)
        self.assertEqual(edit(a, x, 1, replace=True), a)
        self.assertEqual(edit(a, x, 0, replace=True), (7, 8, 0))
        b = (1, 2, 3, 4, 5, 6)
        self.assertEqual(edit(b, x, 5, replace=True), (1, 2, 3, 4, 5, 7))
        self.assertEqual(edit((0,), x, 0), (7, 8, 0))
        self.assertEqual(edit((0,), x, 0, replace=True), (0,))

    def test_rules(self) -> None:
        """Recheck the guards for all possible proposed lengths and return offsets."""
        for n, m, h in product(range(7), repeat=3):
            if h != 6 and h >= m:
                continue
            one = ending(n, 1)
            other = ending(m, 10)
            result = options(one, other, (10 + h,), h)
            self.assertEqual(tuple(result), NAMES)
            self.assertEqual(ordinary(one), n)
            self.assertEqual(result["guard"] is None, h == 6 and n != m)
            self.assertEqual(result["agree"] is None, n != m)
            self.assertEqual(result["respect"] is None, n != m and 0 in one)
            self.assertEqual(result["question"] is None, n != m and 0 in other)
            if h == 6:
                self.assertEqual(result["start"], other)
                self.assertEqual(result["insert"], other)
                self.assertEqual(result["overwrite"], other)
            for answer in result.values():
                if answer:
                    self.assertLessEqual(len(answer), 6)
                    self.assertNotIn(0, answer[:-1])
                    self.assertTrue(0 in answer or len(answer) == 6)

    def test_counts(self) -> None:
        """Include real End in the full score and exclude it from exact sixes."""
        a = ending(0, 1)
        b = ending(6, 1)
        self.assertEqual(type_of_end(a, b), "literal_stops")
        self.assertEqual(type_of_end(b, a), "opening_stops")
        self.assertEqual(type_of_end(a, (4, 0)), "different_ends")
        q = Count()
        q.add(1, a, b, a)
        q.add(1, b, b, a)
        q.add(2, a, a, b)
        self.assertEqual(q.counts(), (3, 1, 2, 2, 1, 2, 3, 2, 1, 1, 0))
