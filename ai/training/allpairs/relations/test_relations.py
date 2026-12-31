"""Check disjoint transfer and counting on invented rows."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

from unittest import TestCase

from .discover import Data, Transfer, half, triples
from .score import agreement, matches


class TestTransfer(TestCase):
    """Verify witness isolation and reflected comparisons."""

    def test_positions(self) -> None:
        """Do not compress punctuation or equate repeated endpoints."""
        self.assertEqual(
            list(triples(["a", "x", "a", ".", "b", "x", "c"])), [("b", "x", "c")]
        )

    def test_disjoint(self) -> None:
        """A forward donor supports one new Mass, its reflection another."""
        data = Data()
        rows = [
            "ace x eel",
            "cat x dog",
            "cat y dog",
            "dog z cat",
            "ace y",
            "ace z",
            "y eel",
            "z eel",
        ]
        pool = data.observe(rows)
        pair = ("ace", "eel")
        self.assertEqual(half(pair[0]), 0)
        self.assertEqual(half("dog"), 1)
        choices = data.candidates(pair, pool)
        self.assertEqual(choices, {"y", "z"})
        model = Transfer(data, pool, 1)
        guesses = model.choose(pair, choices)
        self.assertEqual(guesses[2:4], ["y", "z"])
        self.assertEqual(data.frames[pair], {"x"})
        self.assertEqual(model.joint.support["x"], 1)
        self.assertEqual(agreement(data, pair, ("cat", "dog"))[0], 0.5)

    def test_incidence(self) -> None:
        """Collapse duplicate rows and overlapping similarities only for sets."""
        data = Data()
        data.observe(
            [
                "ace x eel",
                "ace y eel",
                "cat x dog",
                "cat y dog",
                "cat y dog",
                "fox x gem",
            ]
        )
        self.assertEqual(matches(data), 2)
        self.assertEqual(data.counts[("cat", "dog")], 3)
        self.assertEqual(len(data.frames[("cat", "dog")]), 2)
