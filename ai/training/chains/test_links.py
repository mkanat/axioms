"""Small exact examples with known article boundaries and alternatives."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction

from ai.training.chains.links import follow, relation
from ai.training.chains.run import questions
from ai.training.chains.score import Question, Scores, answers, groups


class LinkTest(unittest.TestCase):
    """Use arbitrary names with labels that occur exclusively in other rows."""

    def test_title_and_feedback(self) -> None:
        """A whole name ties its first word until the second step."""
        pages = {
            "A": ("made", "by", "Red", "Grey"),
            "B": ("made", "by", "Green", "Blue"),
            "W": ("from", "1901", "."),
            "Green": ("elsewhere",),
            "Green Blue": ("from", "1910", "."),
        }
        first = relation(pages, [("A", "Red Grey")])
        second = relation(pages, [("W", "1901")])
        ranks = first.score("B", pages["B"], open_width=True)
        methods = follow("B", ranks, pages, second)
        self.assertEqual(methods["heading"], [{"Green": [], "Green Blue": ["1910"]}])
        self.assertEqual(methods["single"], [{"": []}])
        for method in ("supported", "dated", "joint", "joint_form"):
            self.assertEqual(methods[method], [{"Green Blue": ["1910"]}])
        self.assertEqual(methods["rotated"], [{"Green Blue": ["1910"]}, {"Green": []}])
        self.assertEqual(methods["rotated_positive"], methods["joint"])

    def test_competition(self) -> None:
        """A weaker first candidate can overtake a stronger one under multiplication."""
        pages = {
            "A": ("at", "a", "b", "Red"),
            "B": ("at", "a", "b", "Green", "a", "b", "Blue"),
            "W": ("from", "1901", "."),
            "Green": ("from", "1902", "!"),
            "Blue": ("from", "1903", "."),
        }
        first = relation(pages, [("A", "Red")])
        second = relation(pages, [("W", "1901")])
        ranks = first.score("B", pages["B"], open_width=True)
        methods = follow("B", ranks, pages, second)
        self.assertEqual(methods["supported"], [{"Green": ["1902"]}])
        self.assertEqual(methods["joint"], [{"Blue": ["1903"]}])
        extra = follow("B", ranks, pages, second, controls=True)
        reduced = {k: v for k, v in pages.items() if k != "Green"}
        deleted = follow("B", ranks, reduced, second)
        self.assertEqual(extra["remove"], deleted["supported"])

    def test_distinct_articles(self) -> None:
        """Even the strongest title match may never lead back to the same page."""
        pages = {
            "A": ("by", "Red"),
            "B": ("by", "B", "in", "1901", "."),
            "W": ("in", "1900", "."),
        }
        first = relation(pages, [("A", "Red")])
        second = relation(pages, [("W", "1900")])
        ranks = first.score("B", pages["B"], open_width=True)
        result = follow("B", ranks, pages, second)
        self.assertEqual(result["single"], [{"": ["1901"]}])
        self.assertEqual(result["heading"], [{}])
        self.assertEqual(result["joint"], [{}])

    def test_overlap(self) -> None:
        """Detect a date inside a longer Mass and a shortened work title."""
        second = relation({"A": ("from", "1800")}, [("A", "1800")])
        q = Question("novels", "Old Tale ( novel )", "Jane", "birth", "1701")
        pages = {q.title: ("Jane", "170123"), q.person: ("Old", "Tale", "from", "1701")}
        flags = groups(q, pages, second, Counter({"1701": 2}))
        self.assertTrue({"available", "in_work", "mentioned", "repeated"} <= flags)
        self.assertNotIn("strict", flags)

    def test_year_alone(self) -> None:
        """Count an accidental correct year separately from its full route."""
        q = Question("films", "T", "X", "death", "1900")
        score = Scores()
        score.observe(q, [{"Y": ["1900"], "X": ["1900", "1902"]}])
        self.assertEqual(score.person, Fraction(1, 2))
        self.assertEqual(score.date, Fraction(3, 4))
        self.assertEqual(score.path, Fraction(1, 4))

    def test_panels(self) -> None:
        """Use disjoint works with a different creator in every new case."""
        dev = {title for _, title in questions(dev=True)}
        test = {title for _, title in questions(dev=False)}
        names = {q.person for q in answers(dev=False)}
        self.assertEqual((len(dev), len(test), len(names)), (60, 60, 60))
        self.assertFalse(dev & test)
        self.assertFalse(names & {q.person for q in answers(dev=True)})
