"""Audit direction, score, novelty and independence of the test labels."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from fractions import Fraction

from .constraints import column, evaluate, grading, ranking, surrogate, votes


class TestConstraints(unittest.TestCase):
    """Small cases with known answers."""

    def test_columns(self) -> None:
        """Occurrences cannot add votes or cross boundaries."""
        rows: list[tuple[str, ...]] = [("z", "x", "y", "x", "y"), ("z",)]
        self.assertEqual(column(rows, -1)["y"], {"x"})
        self.assertEqual(column(rows, -4), {"y": {"z"}})
        self.assertEqual(column(rows, 4), {"z": {"y"}})

    def test_grade(self) -> None:
        """A gap in original token indices breaks adjacency."""
        test, nouns = grading([[("a", "AT", 0), ("cat", "NN", 1), ("is", "BEZ", 3)]])
        self.assertEqual(test, {"a": {"cat"}})
        self.assertEqual(nouns, {"NN": {"cat"}})

    def test_selection(self) -> None:
        """One perfectly separated pair, shared witnesses removed, unseen signs tied."""
        col = {"a": {f"b{i}" for i in range(20)}, "an": {f"e{i}" for i in range(21)}}
        self.assertEqual(ranking(col, 1), [(Fraction(-1), ("a", "an"))])
        new = {"a": {"b0", "e0", "box", "cat"}, "an": {"ear"}}
        blind, control = evaluate(col, new, None, 1, {"box"})
        self.assertEqual(blind[9:15], (1, 1, 2, 0, 1, 1))
        self.assertEqual(control[9:15], (0, 2, 2, 0, 1, 1))

    def test_substitute(self) -> None:
        """Use other origins and hold the direction fixed."""
        col = {"ax": {"ab"}, "ay": {"cd"}, "by": {"ef"}, "bz": {"gh"}}
        self.assertEqual(surrogate(col, ("ax", "by"), -1), {"ax": {"cd"}, "by": {"gh"}})
        self.assertEqual(
            votes(col, ("ax", "by"), {"cab", "if", "z"}, None),
            {"cab": 1, "if": -1, "z": 0},
        )
