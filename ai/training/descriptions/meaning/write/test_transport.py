# ruff: file-ignore[pytest-unittest-assertion]
"""Mechanistic tests for a displaced word, a changed origin and rival positions."""

from __future__ import annotations

import unittest

from ai.training.descriptions.meaning.lineage.history import History
from ai.training.descriptions.meaning.write.contrast import (
    Case,
    Count,
    Swaps,
    neighboring,
)
from ai.training.descriptions.meaning.write.effects import Relationship, Trial
from ai.training.descriptions.meaning.write.placements import Placement
from ai.training.descriptions.meaning.write.transport import Move


def sample(target: str) -> Move:
    """Move a word before a multiword X to a position after a multiword Y."""
    row = {
        "x": "stone bay",
        "y": "north stonian",
        "i": "3",
        "q": "1",
        "new": "8",
        "marks": "0 0 0 -2",
    }
    trial = Trial(
        tuple(target.split()),
        ("a", "north", "stonian", "queld"),
        ("a", "north", "stonian", "pilot"),
        0,
        row,
    )
    return Move(
        trial,
        Relationship.from_trace(row),
        ("a", "queld", "from", "stone", "bay", "today", "sailor"),
        3,
    )


class TestMotion(unittest.TestCase):
    """Compare only choices measured on the very same positions."""

    def test_orientation(self) -> None:
        """Invert the signs before comparing with occurrence records."""
        h = History(
            {"dx": "2", "dy": "-1", "shapes1": "32", "shapes2": "0", "shapes3": "0"}
        )
        move = sample("a north stonian queld")
        self.assertEqual(move.dx, -2)
        self.assertEqual(move.dy, 1)
        self.assertEqual(h.observed(move.dx, move.dy), (True, True))
        self.assertEqual(h.observed(-move.dx, move.dy), (False, False))
        self.assertEqual(move.reverse(), "sailor")
        values = move.scores()
        for item in (
            "correct",
            "origin",
            "together",
            "mirror_x",
            "mirror_origin",
            "mirror_together",
            "mirror_y",
            "target_actual",
        ):
            self.assertEqual(values[item], 1)
        for item in ("copied", "mirror_opposite", "target_opposite"):
            self.assertEqual(values[item], 0)

    def test_origin_missing(self) -> None:
        """A word at the absolute site can be right even when its origin is wrong."""
        result = sample("a southern agent queld").scores()
        self.assertEqual(result["correct"], 1)
        self.assertEqual(result["together"], 0)
        self.assertEqual(result["mirror_together"], 0)

    def test_compared(self) -> None:
        """Coincidences of frequency and side leave only eligible competitors."""
        move = sample("a north stonian queld")
        choices = neighboring(
            move, {"queld": 1, "today": 3, "from": 1, "sailor": 2, "a": 9}
        )
        self.assertEqual(choices["similar_frequency"], {"from": 1, "sailor": 1})
        self.assertEqual(choices["similar_frequency_same_side"], {"from": 1})
        blank = neighboring(move, {"from": 1})
        self.assertEqual(set(blank["similar_frequency"]), {"a", "sailor", "today"})

    def test_swaps(self) -> None:
        """Each distinct neighboring choice retains all of its supporting articles."""
        case = Case(
            pair=("stone bay", "north stonian"),
            dx=-2,
            dy=1,
            word="queld",
            needed="pilot",
            origin_right=True,
            elsewhere_right=True,
            frame=("",),
            novel=True,
            unknown=True,
        )
        other = case._replace(word="pilot")
        last = case._replace(word="guide", needed="guide")
        examples = Swaps()
        for row in (case, other, other, last):
            examples.add(row)
        self.assertEqual(
            list(examples.compare()),
            [(case, 3, 2), (other, 2, 0), (other, 2, 0), (last, 3, 0)],
        )
        summary = Count()
        for args in examples.compare():
            summary.add(*args)
        self.assertEqual(summary.result()["expected"], "0.666667")
        self.assertEqual(summary.result()["correct"], 3)

    def test_order(self) -> None:
        """Reverse the two blocks, keeping their internal order."""
        example = Placement.from_trace(
            {
                "x": "stone",
                "y": "north stonian",
                "dy": "1",
                "other": "maker agent",
                "second": "smith",
                "mirror": "",
            }
        )
        values = example.score(("maker", "agent", "north", "stonian"))
        self.assertEqual(values["answer_exact"], 1)
        self.assertEqual(values["reversed_exact"], 0)
        self.assertEqual(str(values["answer"]), "1")


if __name__ == "__main__":
    unittest.main()
