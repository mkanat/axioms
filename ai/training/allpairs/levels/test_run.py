"""Check signs, position collisions, support, and invariance to row labels."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from unittest import TestCase

from .run import Row, Tables, diagrams, keys, shared


def row(line: int, words: str) -> Row:
    """Use identity labels so nesting and shuffling coincide."""
    return Row("doc", line, tuple(words), tuple(range(6)))


class TestLevels(TestCase):
    """Checks on small artificial documents."""

    def test_flat(self) -> None:
        """Changing internal length changes a flat displacement but preserves slot."""
        a = row(1, "abcdef")
        b = row(2, "abcdef")
        c = row(3, "abcXdef")
        self.assertEqual(keys(a, b, 5, 0)[0], ("f", "a", 1))
        self.assertEqual(keys(a, b, 0, 5)[0], ("a", "f", 11))
        self.assertEqual(keys(c, b, 0, 5)[0], ("a", "f", 12))
        self.assertEqual(keys(a, b, 0, 5)[2], keys(c, b, 0, 5)[2])

    def test_collision(self) -> None:
        """Two separate edges can hide under the same flat key."""
        a = row(1, "aaaaaa")
        b = row(2, "bbbbbb")
        self.assertEqual(keys(a, b, 0, 0)[0], keys(a, b, 1, 1)[0])
        self.assertNotEqual(keys(a, b, 0, 0)[2], keys(a, b, 1, 1)[2])

    def test_cancellation(self) -> None:
        """Check every binary incidence pattern against direct set intersection."""
        for pattern in product((False, True), repeat=4):
            sets = [{"x"} if flag else set() for flag in pattern]
            ab, cd, ad, cb = diagrams(sets)
            self.assertEqual(shared(sets), ab[0] + cd[0] - ad[0] - cb[0])
            if sum(pattern) != 2:
                self.assertEqual(shared(sets), 0)

    def test_common(self) -> None:
        """Four distinct rows give a decisive vote. Swapping reverses it."""
        tables = Tables()
        rows = [row(i, token * 6) for i, token in enumerate("abcd")]
        tables.observe(rows, list(range(4)))
        hits: Counter[str] = Counter()
        overall, common = tables.margins(rows, hits)
        self.assertEqual(overall, common)
        self.assertEqual(hits["common"], 36)
        self.assertEqual(set(common.values()), {Fraction(144)})
        rows[1], rows[3] = rows[3], rows[1]
        swapped, _ = tables.margins(rows, Counter())
        self.assertEqual(set(swapped.values()), {Fraction(-144)})
        rows[0] = row(0, "xxxxxx")
        _, missing = tables.margins(rows, Counter())
        self.assertEqual(set(missing.values()), {Fraction(0)})
