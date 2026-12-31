"""Check alignment, reachability, consistency and source selection on tiny rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.allpairs.construction.panel import Target, prompts
from ai.training.allpairs.construction.score import depth, intervene
from ai.training.allpairs.construction.search import Search, differences
from ai.training.allpairs.construction.triples import aligned
from ai.training.utterances.changes import Vote


class Rewrites(unittest.TestCase):
    """Use a three-hop chain and a simultaneous decision absent from the chain."""

    source = (1, 3, 5, 7)

    @staticmethod
    def make_writer() -> Search:
        """Construct changes 1→2, 3→4, 5→6, 7→8."""
        return Search(
            {
                (1, 2, 3, 0): Vote(4, 2, 2, 2),
                (3, 4, 5, 0): Vote(6, 2, 2, 2),
                (5, 6, 7, 0): Vote(8, 2, 2, 2),
                (9, 10, 5, 0): Vote(11, 3, 3, 3),
            },
            {(1, 2, 3, 4, 5): 12},
            {(1, 2, 5): 13},
            {(1, 2, 5): 13},
        )

    def test_closure(self) -> None:
        """Refusing an intermediate change removes its descendants."""
        writer = self.make_writer()
        pools, picks = writer.write(self.source, 2)
        self.assertEqual(
            pools["recursive"], {(2, 3, 5, 7), (2, 4, 5, 7), (2, 4, 6, 7), (2, 4, 6, 8)}
        )
        self.assertEqual(depth(writer, self.source, picks["recursive"]), 3)
        self.assertEqual(picks["direct"], (2, 4, 5, 7))
        self.assertEqual(picks["paired"], (2, 4, 12, 7))
        self.assertEqual(picks["flattened"], (2, 4, 13, 7))
        self.assertEqual(picks["matched"], (2, 4, 11, 8))
        self.assertEqual(
            Counter(differences(self.source, row) for row in pools["recursive"]),
            Counter(differences(self.source, row) for row in pools["matched"]),
        )

    def test_veto(self) -> None:
        """Keeping is an explicit decision and can conflict with a later change."""
        writer = self.make_writer()
        writer.rules[(1, 2, 5)] = 5
        pools, picks = writer.write(self.source, 2)
        self.assertNotIn(picks["recursive"], pools["veto"])
        self.assertEqual(picks["veto"], picks["priority"])
        result = intervene(writer, self.source, (2, 3, 5, 7), picks["recursive"])
        self.assertEqual(result["later_fixed"], 2)

    def test_alignment(self) -> None:
        """Check agreement outside the three slots and an unchanged third word."""
        rows: list[tuple[int, tuple[int, ...]]] = [
            (0, (1, 3, 5, 7)),
            (1, (2, 4, 5, 7)),
            (2, (2, 4, 6, 8)),
        ]
        self.assertEqual(list(aligned(rows, 0, 1, 2)), [(rows[0][1], rows[1][1])])
        self.assertEqual(list(aligned(rows, 0, 2, 3)), [])

    def test_panel(self) -> None:
        """Overlapping masks give one source per stratum and ties use row ID."""
        rows: list[tuple[int, tuple[int, ...]]] = [
            (7, (1, 3, 5, 7, 9, 99)),
            (2, (1, 3, 5, 7, 9, 99)),
            (4, (1, 4, 5, 8, 9, 99)),
        ]
        queries = [Target(5, (2, 3, 5, 7, 9, 99))]
        self.assertEqual(
            list(prompts(rows, queries, 5, Counter({(1, 2): 2}))),
            [(5, 2, 0), (5, 4, 2)],
        )
