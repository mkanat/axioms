"""Check occurrence identity, exchangeability controls and the separate examiner."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from .diagnostic import Replay, reassign
from .grade import Exam, Totals, choices, evaluate, exams, ranks
from .positions import (
    METHODS,
    comparisons,
    contexts,
    learn,
    levels,
    shuffled,
    witnessed,
)
from .reserve import reserve


class TestPositions(unittest.TestCase):
    """Check that changing pairings can change an answer with fixed marginals."""

    def test_shared(self) -> None:
        """Require equal marginal comparisons but distinguish the crossed pairing."""
        model = learn(
            {
                "doc": [
                    ("a", "x", "c"),
                    ("b", "x", "d"),
                    ("a", "y", "c"),
                    ("b", "y", "d"),
                    ("b", "z", "c"),
                    ("a", "z", "d"),
                ]
            },
            2,
        )
        scores = dict(comparisons(model, None))["x"]
        self.assertEqual(scores["y"][:3], (1, 1, 1))
        self.assertEqual(scores["z"][:3], (1, 1, 1))
        self.assertEqual((scores["y"][4], scores["z"][4]), (1, 0))
        self.assertEqual(ranks(scores)["y"][:3], ranks(scores)["z"][:3])
        self.assertEqual(set(dict(comparisons(model, 1))["x"]), {"y", "z"})

    def test_edges(self) -> None:
        """Keep repeated masses separate and never cross line breaks."""
        columns = contexts({"doc": [("a", "x", "x"), ("x", "c"), ("x",)]}, {"x"})["x"]
        self.assertEqual(
            columns,
            (
                [None, "a", None, None],
                ["a", "x", None, None],
                ["x", None, "c", None],
                [None] * 4,
            ),
        )
        self.assertEqual(len(witnessed(columns)), 2)
        for col, permuted in zip(columns, shuffled("x", columns), strict=True):
            self.assertCountEqual(col, permuted)

    def test_cartesian(self) -> None:
        """Compare the product shortcut with direct enumeration by signed offset."""
        model = learn(
            {
                "doc": [
                    ("a", "b", "x", "d", "e"),
                    ("e", "x", "d"),
                    ("a", "b", "y", "d"),
                    ("a", "e", "y", "f"),
                ]
            },
            2,
        )
        enumerated = []
        for word in ("x", "y"):
            enumerated.append(
                {
                    (i, a, b)
                    for i, (p, q) in enumerate(combinations(model[word].columns, 2))
                    for a, b in product(p, q)
                }
            )
        first, second = enumerated
        self.assertEqual(
            dict(comparisons(model, None))["x"]["y"][2],
            Fraction(len(first & second), len(first | second)),
        )

    def test_foldout(self) -> None:
        """Keep all three named parts of the foldout in one training half."""
        model = learn({name: [(name, "x", "q")] for name in ("f85", "f86", "fRos")}, 3)
        self.assertEqual(sorted(map(len, model["x"].pairs[-2:])), [0, 3])

    def test_bands(self) -> None:
        """Separate exact overlap boundaries and powers of two."""
        self.assertEqual(levels("oak", "elk", Fraction(1, 10), 4), (2, 1, 3))
        self.assertEqual(levels("oak", "owl", Fraction(99, 1000), 3), (1, 1, 2))


class TestGrading(unittest.TestCase):
    """Check novelty, count matching, coverage and paired changes."""

    def test_held(self) -> None:
        """Keep contacts that were absent for each respective word."""
        train: dict[str, list[tuple[str, ...]]] = {
            "t": [("a", "x", "b"), ("c", "y", "d"), ("e", "z")]
        }
        held: dict[str, list[tuple[str, ...]]] = {
            "u": [("k", "x", "b"), ("k", "y", "b"), ("a", "z", "b")]
        }
        tests = exams(held, learn(train, 1), english=False)
        exam = tests["novel"]
        groups = dict.fromkeys(["y", "z"], (0, 0, 0))
        self.assertEqual(list(choices("x", groups, exam)), [("y", "z")])
        self.assertEqual(list(choices("x", groups, tests["pages"])), [])
        self.assertIsNotNone(exam.held)
        if exam.held is not None:
            exam.held["z"] += 1
        self.assertEqual(list(choices("x", groups, exam)), [])

    def test_agreement(self) -> None:
        """Distinguish high confidence, a reduced tie and repeated words."""
        model = learn({"d": [("x", "y", "z")]}, 1)
        groups = dict.fromkeys(["y", "z"], (0, 0, 0))
        scores: dict[str, tuple[int, ...]] = {"y": (1,) * 7, "z": (0,) * 7}
        exam = Exam({"x": {"a"}, "y": {"a"}, "z": {"b"}})
        counts, example = evaluate("x", model, groups, scores, exam)
        self.assertEqual(example, ("x", "y", "z", 1, 1, 1, 1, 1))
        self.assertTrue(all(c.total() == 1 for c in counts.values()))
        self.assertFalse(evaluate("x", model, groups, scores, exam)[1])
        scores["y"] = (1, 1, 1, 1, 1, 0, 1)
        self.assertFalse(evaluate("x", model, groups, scores, exam)[0]["agree"])

    def test_credit(self) -> None:
        """Count both directions of all changes and weight targets equally."""
        total = Totals()
        total.add(
            Counter(
                (*([a] * (len(METHODS) - 1)), b)
                for a, b in product((-1, 0, 1), repeat=2)
            )
        )
        total.add(Counter({(1,) * len(METHODS): 1}))
        immediate, *_, joint = total.report()
        self.assertEqual(
            immediate, ("immediate", 2, 10, "1.500000000", 4, 3, 1, 1, 1, 1, 1, 1)
        )
        self.assertEqual(joint[-6:], (0,) * 6)

    def test_replay(self) -> None:
        """A repeated winner gets one vote per target and winner, besides raw votes."""
        edges = [("a", "b"), ("a", "c"), ("a", "d")]
        groups = [(["a", "b", "c", "d"], {"a"}), (["e", "f", "g"], {"e", "g"})]
        self.assertEqual(reassign(groups, 0, "x"), {"a", "e", "g"})
        for draw in range(1, 5):
            assigned = reassign(groups, draw, "x")
            for words, related in groups:
                self.assertEqual(len(assigned.intersection(words)), len(related))
        replay = Replay()
        replay.add("s0", "x", edges, {"a"})
        replay.add("s0", "y", edges, {"b"})
        self.assertEqual(replay.report(), (4, 3, 2, "0.500000000", 2, 1, 1, 1))

    def test_reserve(self) -> None:
        """Use a reserved word once, even if the examiner never scores that pair."""
        scores: dict[str, tuple[int, ...]] = {
            "a": (0,) * 7,
            "b": (1,) * 7,
            "c": (2,) * 7,
        }
        used: set[str] = set()
        self.assertEqual(
            reserve("x", {(0, 0, 0): ["b", "a"]}, scores, used), ("a", "b", (-1,) * 5)
        )
        self.assertIsNone(reserve("y", {(0, 0, 0): ["c", "b"]}, scores, used))
        self.assertEqual(used, {"x", "a", "b"})
