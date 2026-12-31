"""Check the additional exposure and book screens on synthetic examples."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from ai.training.bridges.checks.controls import (
    METHODS,
    Comparison,
    Replay,
    agreement,
    contrasts,
    frequent,
    quota,
    window,
)
from ai.training.bridges.compare import Confirmation, Experiment, Test
from ai.training.bridges.probe import Evidence
from ai.training.bridges.propose import Offer
from ai.training.bridges.sets import Words
from ai.training.bridges.tables import Books
from ai.training.completion.index import Index, build


def offer(i: int, rank: int = 1) -> Confirmation:
    """Supply the donor and rank with one observed target in pairing order."""
    item = Offer(0, 1, i, rank, "fox", 3, 2, 2)
    seen = [Evidence(count=3, books=2), Evidence(), Evidence()]
    return Confirmation(item, seen, [Evidence()] * 3)


class Controls(unittest.TestCase):
    """Exercise the screens without the large book collection."""

    def fixture(self) -> Replay:
        """Write one B book and six C books, one paragraph each."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        text = root / "rows"
        text.write_text(
            "gold fox\n"
            "red fox and red fox\n"
            "one red fox\n"
            "blue dog\n"
            "blue dog\n"
            "a b c d e green frog f g h i j\n"
            "new calf and new calf\n",
            encoding="utf-8",
        )
        build(text, root / "index")
        index = Index(root / "index")
        books = Books(list("abcdefg"), list(index.starts), 1)
        return Replay(index, books)

    def test_windows(self) -> None:
        """Require two books, then check context changes separately from halves."""
        replay = self.fixture()
        seen = Evidence(count=3, books=2)
        self.assertEqual(replay.support("red", "fox", 1, seen), (1, 0))
        self.assertEqual(replay.support("fox", "red", -1, seen), (1, 0))
        self.assertEqual(replay.support("red", "fox", -1, Evidence()), (0, 0))
        twice = Evidence(count=2, books=2)
        self.assertEqual(replay.support("blue", "dog", 1, twice), (0, 1))
        repeated = Evidence(count=2, books=1)
        self.assertEqual(replay.support("new", "calf", 1, repeated), (0, 0))
        end = replay.index.starts[3] + 1
        self.assertEqual(
            window(replay.index, end),
            tuple(replay.index.encode(["blue", "dog"])),
        )
        end = replay.index.starts[5] + 6
        expected = replay.index.encode(
            ["b", "c", "d", "e", "green", "frog", "f", "g", "h", "i"]
        )
        self.assertEqual(window(replay.index, end), tuple(expected))

    def test_consistency(self) -> None:
        """Reject a missing C witness or a purportedly new B adjacency."""
        replay = self.fixture()
        with self.assertRaisesRegex(ValueError, "disagree"):
            replay.support("red", "fox", 1, Evidence())
        with self.assertRaisesRegex(ValueError, "already seen"):
            replay.support("gold", "fox", 1, Evidence(count=1, books=1))

    def test_quota(self) -> None:
        """A missing donor excludes the quartet from the balanced sample."""
        group = Words(("gold", "red", "blue", "one"), 0, 0, 0, Fraction(1, 5))
        choices: dict[str, tuple[int, ...]] = dict.fromkeys(METHODS, (0,))
        choices["crossed"] = (1, 2)
        trial = Test(0, group, choices, [offer(i) for i in range(3)])
        self.assertEqual(quota(trial), 0)
        trial.later.extend([offer(3), offer(1, 2)])
        self.assertEqual(quota(trial), 1)
        self.assertEqual(len(trial.restrict(quota(trial)).later), 4)
        self.assertEqual(frequent([50, 90, 90]), (1, 2))
        scores = Comparison()
        scores.add(trial, 0, [50, 90, 90], [1, 0, 1])
        self.assertEqual(scores.hits["narrow"], 1)
        self.assertEqual(scores.hits["frequent"], Fraction(1, 2))
        self.assertEqual(scores.hits["crossed"], Fraction(1, 2))
        self.assertEqual(agreement([trial], "raw"), {"same": 1, "tied": 1})
        self.assertEqual(agreement([trial], "crossed"), {"excluded": 1, "won": 1})
        choices["raw"] = (0, 1)
        self.assertEqual(agreement([trial], "raw"), {"included_in_tie": 1, "won": 1})

    def test_screens(self) -> None:
        """Keep or drop all three recipients together at each boundary."""
        replay = self.fixture()
        words = {"red": 100, "blue": 50, "one": 80}
        study = Experiment({}, {(x, "fox", -1): Evidence() for x in words}, {})
        one = dict(contrasts(study, replay, words, offer(0), 1))
        self.assertEqual(one["similar_frequency"], [1, 0, 0])
        self.assertIn("both_unseen", one)
        words["red"] += 1
        study.a[("one", "fox", -1)] = Evidence(count=1)
        two = dict(contrasts(study, replay, words, offer(0, 2), 1))
        self.assertNotIn("similar_frequency", two)
        self.assertNotIn("both_unseen", two)
        self.assertNotIn("equal_quota", two)
        self.assertEqual(two["all"], one["all"])
