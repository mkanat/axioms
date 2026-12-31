"""Small checks independent of the corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

from unittest import TestCase

from .audit import Scores, predict
from .observe import NAMES, TARGETS, choose, concordance, matched, observe


class QuestionTest(TestCase):
    """Check the roles of witness identity, repetition and selection."""

    def test_intersection(self) -> None:
        """A pair of positions needs one row. Duplicates match up to the lower count."""
        rows = ["a x b", "c x d", "a x b", "a y d", "c y b", "a y d"]
        data = observe(
            ["x", "y", "a"],
            [
                [(i, 1, rows[i].split()) for i in range(3)],
                [(i, 1, rows[i].split()) for i in range(3, 6)],
                [(0, 0, rows[0].split())],
            ],
            range(14),
        )
        self.assertEqual(data[NAMES.index("share-1")][1], 3)
        self.assertEqual(data[TARGETS[1]][1], 2)
        self.assertEqual(data[TARGETS[2]][1], 0)
        self.assertEqual(data[TARGETS[0]][6], 1)
        self.assertEqual(data[TARGETS[0]][2], 0)

    def test_selection(self) -> None:
        """Ignore joint ties and withhold each target in its own proxy search."""
        self.assertEqual(concordance((3, 4), (5, 2)), -1)
        ballots = [(0, 0)] * 16
        ballots[2] = (7, 0)
        ballots[6] = (3, 0)
        choices = choose(ballots, ballots)
        self.assertEqual(choices[:3], [2, 6, 2])
        first = [1, -1] + [0] * 14
        second = [1, 1] + [0] * 14
        self.assertEqual(predict(first, second, choices, 0)[:4], [0, 0, 1, 1])

    def test_pairing(self) -> None:
        """Discard odd remainders before starting a new octave."""
        self.assertEqual(matched([4, 5, 6, 8, 10]), [(0, 1), (3, 4)])

    def test_flips(self) -> None:
        """A change from abstention is neither a win nor a loss reversal."""
        scores = Scores()
        scores.add("target", -1, [0, 1, -1] + [0] * 7)
        self.assertEqual(scores.groups["target"][0], [0, 1, 0, 1, 0, 0, 0])
        self.assertEqual(scores.groups["target"][2], [1, 0, 0, 1, 0, 1, 0])
