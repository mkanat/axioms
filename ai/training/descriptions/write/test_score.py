# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check answer accounting, through-End comparisons and source reconstruction."""

from __future__ import annotations

import unittest

from ai.training.descriptions.write.moves import parse, splice
from ai.training.descriptions.write.score import Answer, Figures, answer, groups


class TestCounting(unittest.TestCase):
    """Ensure that the attempt to stop is scored separately from abstention."""

    def test_end(self) -> None:
        """Immediate End is a correct single answer while an empty pass misses."""
        end = answer("8\t4\tend\t\n", 8, 4)
        abstain = answer("8\t4\tpass\t\n", 8, 4)
        self.assertNotEqual(end.start(), abstain.start())
        trial = Figures()
        trial.add(8, end, end, abstain)
        score = trial.record()
        self.assertEqual(
            (score["exact"], score["gain_next"], score["exact_end"]), (1, 1, 1)
        )

    def test_length(self) -> None:
        """A known start or even an exact spelling without termination is insufficient."""
        value = Answer("end", ("new", "row"))
        cutoff = Answer("limit", value.words)
        other = Answer("end", ("new", "column"))
        trial = Figures()
        trial.add(8, value, value, other)
        trial.add(8, value, cutoff, value)
        trial.add(10, value, other, value)
        score = trial.record()
        self.assertEqual((score["pages_up"], score["pages_down"]), (0, 1))
        self.assertEqual(
            (score["next"], score["exact"], score["correct_length"]), (3, 1, 2)
        )
        self.assertEqual(
            (score["gain"], score["loss"], score["net_without_best_ten"]), (1, 2, -1)
        )

    def test_groups(self) -> None:
        """The end-only trial and exact substring sets are disjoint."""
        p = ("a", "country", "in", "asia")
        d = ("country", "in", "asia")
        self.assertEqual(
            list(groups(p, d, 0, blank=True)), ["all", "pairs", "in_prompt"]
        )
        self.assertEqual(list(groups(p, d, 3, blank=False)), ["all", "pairs", "stop"])
        self.assertEqual(list(groups((), d, 3, blank=False)), ["all"])

    def test_assignment(self) -> None:
        """Wrong ordinals and unused positions fail loudly."""
        with self.assertRaises(ValueError):
            answer("8\t4\tend\t\n", 9, 4)
        with self.assertRaises(ValueError):
            parse("9 8 7 6 5 0 1 1")

    def test_positions(self) -> None:
        """Exchange the later word before changing the earlier width."""
        s = parse("1 5 1 1 6 4 1 2  0 0 0 2 1 1 8  5 4 2 1 1 2 5")
        self.assertEqual(s.page, 5)
        self.assertEqual(
            splice(
                ("hat", "and", "pen"),
                ("red", "hat", "or", "book", "or", "ink"),
                s.moves,
            ),
            ("red", "hat", "and", "ink"),
        )
