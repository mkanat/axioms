# ruff: file-ignore[pytest-unittest-assertion]
"""Check the public explanation of direct and intermediate evidence."""

from __future__ import annotations

from unittest import TestCase

from ai.training.revisions.meaning.examples.why import answer, detail, offsets
from ai.training.revisions.meaning.verify.replay import EDIT, PATHWAY, Event, Visit

FRAME = (1, 2, 3, 4)


class EvidenceTest(TestCase):
    """The description must distinguish observations, their directions and ties."""

    def test_offsets(self) -> None:
        """Render signed positions with the leftmost first."""
        self.assertEqual(offsets({2, 3, 0}), "-2,+1,+2")
        self.assertEqual(offsets(set()), "none")

    def test_reporting(self) -> None:
        """A reverse occurrence is ineligible for the directional comparison."""
        events = [
            Event(7, forward=True, sides=(8, 2, 3, 8), line=8),
            Event(9, forward=False, sides=FRAME, line=5),
            Event(9, forward=False, sides=FRAME, line=6),
        ]
        self.assertIn(
            "page count 2, first training window 5", detail(events, FRAME, "common")
        )
        self.assertIn("4 on 1/2 pages", detail(events, FRAME, "ranked"))
        self.assertIn("Y to X, -2,-1,+1,+2", detail(events, FRAME, "ranked"))
        self.assertIn("2 on 2/2 pages", detail(events, FRAME, "near"))
        self.assertIn("2 on 1/1 pages", detail(events, FRAME, "aligned"))
        self.assertIn("X to Y, -1,+1", detail(events, FRAME, "aligned"))

    def test_expose_only_five_integers(self) -> None:
        """One direct option and a single intermediary can yield different words."""
        edits = {7: bytearray(EDIT.pack(52, 7, 3, *FRAME, 1, 9))}
        links = {7: bytearray(PATHWAY.pack(7, 12, 1, 1, 3, 0, 1, 0, 0, 0, 0, 3))}
        response = answer(
            "7 1 2 3 4", edits, links, lambda _: Visit(0, ({}, {}, {}, {}))
        )
        self.assertEqual(response.answers["ranked"], 3)
        self.assertEqual(response.answers["joint_first"], 12)
        self.assertEqual(response.pool.indirect[12].chain, 0)
