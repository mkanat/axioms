# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the independent contrast selection against every pair in small groups."""

from __future__ import annotations

import unittest
from itertools import product

from ai.training.descriptions.order.delete.pairs import (
    Reference,
    Written,
    assess,
    choose,
)


def exhaustive(group: list[Reference], *, unique: bool) -> tuple[int, int] | None:
    """Test candidate pairs in the declared priority order."""
    for j, y in enumerate(group):
        for x in group[:j]:
            if x.word == y.word:
                continue
            counts = [p.paragraph.split().count(t.word) for p in (x, y) for t in (x, y)]
            if min(counts) > 0 and (not unique or max(counts) == 1):
                return x.ordinal, y.ordinal
    return None


class Pairs(unittest.TestCase):
    """Check data separation and edge cases without reading an article."""

    def test_first(self) -> None:
        """The efficient selection agrees with direct enumeration."""
        labels = (
            ("a", "a b"),
            ("b", "b c"),
            ("c", "a b c c"),
            ("b", "a a b"),
            ("c", "a b c"),
            ("a", "b c"),
        )
        for sample in product(labels, repeat=4):
            articles = [Reference(i + 10, *pair) for i, pair in enumerate(sample)]
            for unique in (False, True):
                self.assertEqual(
                    choose(articles, both=True, unique=unique),
                    exhaustive(articles, unique=unique),
                )

    def test_assignment(self) -> None:
        """Keep missing-word and order success separate and count ties at zero."""
        x = Written(
            ("a",),
            "b",
            observed=True,
            order=True,
            selected={"position": "b", "presence": "b", "pass": "", "wrong": "c"},
        )
        y = Written(
            ("a",),
            "c",
            observed=True,
            order=False,
            selected={"position": "c", "presence": "b", "pass": "", "wrong": "b"},
        )
        self.assertEqual(
            assess(x, y, "position", both=True), (1, 0, 0, 0, 1, 0, 1, 0, 0)
        )
        self.assertEqual(assess(x, y, "wrong", both=True)[-3:], (0, 1, 0))
        self.assertEqual(assess(x, y, "presence", both=True)[-3:], (0, 0, 1))
        self.assertEqual(assess(x, y, "pass", both=True)[-3:], (0, 0, 1))
        with self.assertRaises(ValueError):
            assess(x, y._replace(selected={"presence": "c"}), "presence", both=True)
