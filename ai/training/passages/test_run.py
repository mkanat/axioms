"""Check agreement and exposure rules independently of downloaded data."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.passages.feedback import Loop
from ai.training.passages.run import (
    History,
    Index,
    Match,
    Results,
    agree,
    frame,
    groups,
)


class PassageTest(unittest.TestCase):
    """Small alignments with known signed offsets."""

    def test_origins(self) -> None:
        """Double indexing cannot double count. A hole cannot close a gap."""
        index = Index()
        index.add(["a", "red", "fox", "ran", "."], 1)
        index.add(["a", "", "dog", "ran", "."], 2)
        full, recent = index.align(("a", "red", "ran", "."), start=2)
        self.assertEqual(full, Match((4, 2), Counter(fox=1)))
        self.assertEqual(recent, Match((3, 1), Counter(dog=1)))
        self.assertNotIn("", index.frequency)

    def test_empty_offsets(self) -> None:
        """Missing far origins cannot match each other."""
        index = Index()
        index.add(["one", "two", "three"], 0)
        full, _ = index.align(("", "one", "three", ""))
        self.assertEqual(full, Match((2, 2), Counter(two=1)))

    def test_agreement(self) -> None:
        """A shared candidate can beat both separate winners."""
        static = Match((4, 2), Counter(cat=6, dog=1))
        doc = Match((2, 1), Counter(wolf=2, dog=1))
        self.assertEqual(agree(static, doc, Match(), doc.counts), {"dog"})

    def test_independent_positions(self) -> None:
        """Different witnesses can satisfy the two sides of a trial slot."""
        history = History()
        history.add(["our", "horse", "ran"], 0, ("decoy", []))
        history.add(["the", "horse", "jumped"], 1, ("decoy", []))
        history.add(["the", "dog", "jumped"], 2, ("decoy", []))
        query = ("", "the", "ran", "")
        static = Match((2, 2), Counter(dog=10, horse=1))
        self.assertEqual(history.independent(static, query), {"horse"})
        self.assertIn("new slot", groups(history, query, "horse", 1))

    def test_exposure(self) -> None:
        """A hidden answer stays unavailable until an independent observation."""
        history = History()
        train = Index()
        train.add(["the", "red", "fox", "ran", "."], 1)
        masked = ["the", "red", "", "ran", "."]
        query = frame(masked, 2)
        history.add(masked, 2, ("decoy", []))
        self.assertEqual(history.predict(train, query, 3)["agreement"], {"fox"})
        self.assertIn("new slot", groups(history, query, "hare", 0))
        history.add(["the", "red", "hare", "ran", "."], 3, ("decoy", []))
        self.assertEqual(history.predict(train, query, 4)["agreement"], {"hare"})
        self.assertIn("witnessed slot", groups(history, query, "dog", 0))
        self.assertIn("no repeated triple", groups(history, query, "dog", 0))
        self.assertIn("unseen but visible", groups(history, query, "hare", 0))
        self.assertEqual(history.document.frequency, history.shuffled.frequency)

    def test_feedback(self) -> None:
        """Omitting the last guess leaves its neighbors and older rows intact."""
        train = Index()
        train.add(["the", "red", "fox", "ran", "."], 0)
        masked = ["the", "red", "", "ran", "."]
        loop = Loop()
        loop.advance(masked, 1, 2, {"hare"})
        loop.advance(["yes", "."], 2, None, set())
        query = frame(masked, 2)
        self.assertEqual(loop.predict(train, query, 0), ({"fox"}, {"hare"}, {"fox"}))
        self.assertEqual(masked[2], "")
        loop.advance(masked, 3, 2, {"wolf", "cat"})
        self.assertEqual(loop.predict(train, query, 0), ({"fox"}, {"hare"}, None))
        self.assertNotIn("wolf", loop.filled.frequency)

    def test_credit(self) -> None:
        """Abstention earns zero and a two-way tie earns half."""
        results = Results()
        picks = {"train": set[str](), "agreement": {"red", "blue"}}
        self.assertEqual(results.record("doc", "red", picks, ["all"]), 0.5)
