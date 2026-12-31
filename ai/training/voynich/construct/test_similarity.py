"""Check directional alignment and the independent exams."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter

from . import data
from .similarity import (
    Alignment,
    compare,
    contacts,
    credit,
    exams,
    merge,
    partners,
    shuffled,
)


class TestSimilarity(unittest.TestCase):
    """Exercise the training and grading stages separately."""

    def test_partner(self) -> None:
        """Require mutual preference and two distinct outward witnesses."""
        groups = {"a": {"x", "y"}, "b": {"x", "y"}, "c": {"x", "y", "z"}, "d": {"y"}}
        self.assertEqual(partners(groups), {"a": "b", "b": "a"})
        self.assertEqual(
            merge({"q": {"a", "b", "d"}}, partners(groups)), {"q": {"a", "d"}}
        )
        control = shuffled({"a": "b", "b": "a", "c": "d", "d": "c"})
        self.assertTrue(all(control[y] == x and x != y for x, y in control.items()))

    def test_remove(self) -> None:
        """Blocking one column leaves the other direction intact."""
        result = contacts([("x", "a", "x"), ("a", "x")], {"+1x"})
        self.assertEqual(result["a"], {"-1x"})
        self.assertEqual(result["x"], {"+1a", "-1a"})

    def test_held(self) -> None:
        """Exclude previously witnessed positions from each held row."""
        model = Alignment([], set(), [{"a": {"+1x"}}], {})
        pages, new = exams(model, {"doc": [("x", "a", "y"), ("x", "b", "y")]})
        self.assertEqual(pages["a"] & pages["b"], {"doc"})
        self.assertEqual(new["a"] & new["b"], {"-1y"})

    def test_credit(self) -> None:
        """Pair every positive with every negative and split ties."""
        self.assertEqual(credit([(1.0, 0.0), (0.0, 0.0)], [(0.0, 0.0)]), (0.75, 0.5))

    @unittest.skipUnless(data.SOURCE.is_file(), "Local ZL3b source")
    def test_illustration(self) -> None:
        """Reproduce the first example and both fresh contacts in the held text."""
        train, held = data.divide(data.SOURCE, "s0")
        model = Alignment.learn(data.lines(train))
        self.assertTrue(
            any(
                x == "pchedy" and y == "shar" and {"chol", "dal"} <= g
                for d, x, y, g in model.groups
                if d == 1
            )
        )
        for row, shared, total in zip(
            model.rows[:2], (75, 79), (550, 533), strict=True
        ):
            self.assertEqual(len(row["chol"] & row["dal"]), shared)
            self.assertEqual(len(row["chol"] | row["dal"]), total)
        self.assertEqual(model.mates["-1kol"], "-1tol")
        _, novel = exams(model, {"held": data.lines(held)})
        self.assertEqual(novel["chol"] & novel["dal"], {"+1qokeey"})

    def test_decisions(self) -> None:
        """Only credit a new decision when the literal rows tied."""
        c: Counter[str] = Counter()
        compare(c, [(0.5, 0.6, 0.2, 0.0)], [(0.5, 0.4, 0.3, 0.0), (1.0, 0.2, 0.2, 0.0)])
        self.assertEqual(
            (c["n"], c["literal"], c["aligned"], c["shuffled"]), (2, 1, 4, 1)
        )
        self.assertEqual(
            (c["breaks"], c["right"], c["control"], c["correct"]), (1, 1, 1, 0)
        )
