# ruff: file-ignore[pytest-unittest-assertion]
"""Check the overlap of two author-free confirmation decisions."""

from __future__ import annotations

import unittest
from struct import pack

from ai.training.prose.joint.check.collect import Corpus
from ai.training.prose.joint.check.confirm import (
    CELLS,
    NEAREST,
    PRIORITY,
    Cut,
    Evidence,
    Scoring,
)
from ai.training.prose.joint.check.distinct import Comparison, eligible, pattern, role
from ai.training.prose.joint.check.replay import CHOICES, Record


def example(cells: int, nearest: int, actual: int) -> Cut:
    """Keep the original change at 4 versus 5 for One."""
    votes = [4] * len(CHOICES)
    votes[CELLS] = cells
    votes[NEAREST] = nearest
    votes[PRIORITY] = 4
    evidence = Evidence(7, 5, (Record(),) * len(CHOICES), tuple(votes))
    return Cut(evidence, 2, 5, actual, 2, (1, 0))


class Distinct(unittest.TestCase):
    """Guard screen intersections and cases where both changes miss."""

    def test_agreement(self) -> None:
        """Compare all four decision patterns on one article."""
        changes = [
            example(4, 5, 4),
            example(4, 5, 5),
            example(5, 4, 5),
            example(4, 4, 8),
            example(3, 2, 4),
        ]
        self.assertEqual(
            [role(c) for c in changes], ["gain", "loss", "decline", "", ""]
        )
        self.assertEqual(
            [pattern(c) for c in changes],
            ["cells_only", "cells_only", "nearest_only", "both", "neither"],
        )
        result = Comparison()
        for c in changes:
            result.add(c)
        self.assertEqual(
            (result.n, result.pages, result.cells, result.nearest), (5, 1, 2, 1)
        )
        self.assertEqual(result.both.values(), (2, 1, 1, 0))

    def test_screen(self) -> None:
        """Retain only complete alphabetic openings with both absences and no reuse."""
        scoring = Scoring.__new__(Scoring)
        scoring.letters = bytes([0] + [1] * 10)
        inner = Corpus.__new__(Corpus)
        inner.first = [0, 8]
        inner.text = memoryview(pack("<11I", 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 0)).cast("I")
        scoring.source = inner
        c = example(4, 6, 4)
        labels = ["both_absent", "clear", "other_pages"]
        self.assertIn("other_letters", eligible(c, scoring, labels))
        self.assertNotIn(
            "other_letters", eligible(c._replace(actual=0), scoring, labels)
        )
        self.assertNotIn("letters", eligible(c, scoring, ["both_absent"]))
