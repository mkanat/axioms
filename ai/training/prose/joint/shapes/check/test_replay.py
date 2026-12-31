# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise each stage on hand-counted rows without downloaded data."""

from __future__ import annotations

import unittest

from ai.training.prose.joint.shapes.check.cells import (
    Counts,
    choose,
    count,
    prepare,
    project,
)
from ai.training.prose.joint.shapes.check.openings import SILENT, Choice, Index, turns
from ai.training.prose.joint.shapes.check.replay import Comparison

END = 0
X = (1, 2, 3, 4, 5)
Y = 6


class Placements(unittest.TestCase):
    """Check the exact conditions under which two replies can be tied."""

    def test_end(self) -> None:
        """A first-column tie can be between End and a word."""
        targets = [(1, X)]
        result = Index([(1, (5,)), (2, (5, 6))], targets).decide(X)
        self.assertEqual(result.options, (Choice(END, 2), Choice(6, 4)))
        self.assertEqual(result.one, END)
        self.assertEqual(result.three, SILENT)

    def test_tie(self) -> None:
        """Lead with the earliest first support even if another site supplies the rest."""
        train = [
            (1, (4, 5, 8, 9)),
            (1, (4, 5, 7)),
            (1, (4, 5, 8, 10)),
            (1, (4, 5, 8, 10)),
            (1, (4, 5, 7)),
            (1, (4, 5, 7)),
            (2, (5, 7)),
            (3, (5, 7)),
        ]
        vote = Index(train, [(1, X)]).decide(X)
        self.assertEqual((vote.width, vote.one, vote.three, vote.short), (2, 8, 7, 7))
        self.assertEqual(vote.options, (Choice(8, 12), Choice(7, 8)))

    def test_cap(self) -> None:
        """Test both sides of the 256-site cap and of the five-position exclusion."""
        train = [(1, (5, 7)), (2, (5, 8))]
        target = [(1, X)]
        self.assertEqual(len(Index(train * 128, target).decide(X).options), 2)
        self.assertFalse(Index(train * 129, target).decide(X).options)
        self.assertFalse(Index([(1, (*X, 7)), (2, (*X, 8))], target).decide(X).options)

    def test_overlap(self) -> None:
        """Mark embedded whole paragraphs and 32-position runs independently."""
        training = [(1, tuple(range(1, 40)))]
        target = [(2, (5, 6, 7)), (3, (*range(5, 37), 100)), (4, (*range(5, 36), 100))]
        checked = turns(Index(training, target), target)
        self.assertEqual(
            {(t.article, t.clear) for t in checked}, {(2, False), (3, False), (4, True)}
        )


class Evidence(unittest.TestCase):
    """Verify the matrix counts and relative votes."""

    def test_no_crossing(self) -> None:
        """A separate row cannot supply a position after an intervening End."""
        table = prepare([(X, Y), (X, END)])
        count([X, (Y,)], table)
        self.assertEqual(project(table, X, Y).flatten(), (0,) * 45)
        self.assertEqual(
            project(table, X, END).flatten(), (1,) * 15 + (0,) * 15 + (1,) * 15
        )

    def test_repeated(self) -> None:
        """Every repeated position contributes in its own cells."""
        prefix = (6, 7, 6, 7, 6)
        table = prepare([(prefix, 7)])
        count([(*prefix, 7)], table)
        obs = project(table, prefix, 7)
        self.assertEqual(obs.singles, (3, 2, 2, 1, 1))
        self.assertEqual(obs.joint, (2, 2, 2, 1, 1, 1, 1, 1, 1, 1))
        self.assertEqual(obs.loose_pairs, (6, 3, 6, 3, 6))

    def test_all_votes(self) -> None:
        """Synthetic ballots separate most cells, repeated evidence and number of votes."""
        first = (1,) + (0,) * 9
        second = (0, 0, 1, 0, 1) + (0,) * 5
        a = Counts((4, 0, 0, 0, 0), first, (0,) * 5, first, (4, 0, 0, 0, 0), first)
        b = Counts(
            (1, 1, 1, 0, 0), second, (0,) * 5, (0,) * 10, (1, 1, 1, 0, 0), second
        )
        self.assertEqual(
            choose([a, b], (1, 10)), (0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 0, 1)
        )
        self.assertEqual(choose([a, a], (1, 1)), (0,) * 17)

    def test_page_signs(self) -> None:
        """Opposite choices within a page can contribute a tie in the page total."""
        train = [(10, (5, 7)), (11, (5, 8))]
        target = [(1, (5,)), (1, (8,)), (2, (7,))]
        comparison = Comparison()
        for t, a, b in zip(
            turns(Index(train, target), target), (0, 8, 7), (7, 0, 0), strict=True
        ):
            comparison.add(t.article, t.truth, a, b, available=True)
        self.assertEqual(comparison.row(), (2, 3, 3, 1, 2, 3, 2, 1, 1, 0, 1, 0))
