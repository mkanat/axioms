"""Test the change of origin and controls on short invented pages."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest

from ai.training.paragraph_facts.career.discover import (
    Alignment,
    align,
    intervals,
    nearby,
    origins,
    supported,
)
from ai.training.paragraph_facts.career.predict import BLANK, Rules, choose, compare
from ai.training.paragraph_facts.career.score import Item

RULES = Rules(
    ("league", "played"),
    ("debut", "final"),
    reverse=False,
    forms=frozenset({("at", "or")}),
)
WORDS = [
    "someone",
    "played",
    "in",
    "1850",
    "league",
    "at",
    "1900",
    "or",
    "1904",
    "and",
    "1930",
]


class Study(unittest.TestCase):
    """Check page votes, signed positions and sensitivity to crossing the cues."""

    def test_nearby(self) -> None:
        """Respect exact tokens, width, terminal marks, rows and the twelve steps."""
        row = "1900 . 1901 DeBuT 192 1902 ! 1903 1900s debut"
        self.assertEqual(
            list(nearby((row, "1904", "final " + "a " * 11 + "1905 1906"))),
            [
                ("debut", -1, "1901"),
                ("debut", 2, "1902"),
                ("debut", -2, "1903"),
                ("final", 12, "1905"),
            ],
        )

    def test_counts(self) -> None:
        """Reversing the repeated spellings reverses the inferred order."""
        lead = ["1850", "league", "at", "1900", "or", "1904"]
        self.assertEqual(
            dict(origins(lead)), {"at": ("1900", "1904"), "league": ("1900", "1904")}
        )
        hit = {"debut": {"1904"}, "final": {"1900"}}
        other = {"debut": {"1991"}, "final": {"1990"}}
        more = ["league", "1990", "then", "1991"]
        rows = [(lead, hit), (more, other)]
        best = align(rows)[0]
        self.assertEqual(best, Alignment(RULES.cues, "league", (0, 2), (2, 0)))
        self.assertTrue(best.reverse())
        self.assertFalse(supported(best))
        self.assertTrue(supported(align(rows * 25)[0]))
        self.assertEqual(align(rows, 1), [])
        self.assertEqual(
            intervals(rows * 10, best),
            [(("at", "or"), 10, 0), (("league", "then"), 10, 0)],
        )

    def test_ranks(self) -> None:
        """Prefer strong origins within a paragraph and the earlier paragraph across rows."""
        result = choose([WORDS], RULES)
        self.assertEqual(result.origin, "league")
        self.assertEqual(result.basic, ("1900", "1930"))
        self.assertEqual(result.both, ("1900", "1904"))
        self.assertEqual(
            choose([WORDS], RULES._replace(reverse=True)).both, ("1904", "1900")
        )
        self.assertEqual(
            choose([["played", "2000"], WORDS], RULES).both, ("2000", "2000")
        )
        self.assertEqual(choose([["league"], ["2000"]], RULES).both, BLANK)

    def test_controls(self) -> None:
        """Keep missing pages, equal year pairs and unavailable candidates separate."""
        self.assertEqual(set(compare((), RULES)[1].values()), {BLANK})
        rows = (
            "( 1800 1900 ) major league baseball",
            "played in 1875",
            "1875 debut . final 1875",
        )
        trace, table, cues, cover = compare(rows, RULES)
        same = ("1875", "1875")
        self.assertEqual(table["raw"], ("1800", "1900"))
        self.assertEqual(table["lead"], BLANK)
        self.assertEqual(cues, [0, 2])
        for method in ("near", "topic", "skip_two", "parenthesis", "both", "popular"):
            self.assertEqual(table[method], same)
        item = Item("x", "1", trace, table, cues, cover, same)
        self.assertTrue(item.hit())
        self.assertFalse(item.possible(0))
        self.assertTrue(item.possible(1))
        self.assertEqual(compare(("",) * 5 + rows, RULES)[1]["both"], BLANK)
