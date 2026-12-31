# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check labels and positions of generated repeat proposals."""

from __future__ import annotations

from unittest import TestCase

from ai.training.prose.opening.following.again import (
    Positions,
    Second,
    panels,
    parse,
    twice,
)
from ai.training.prose.opening.following.records import Case, Start
from ai.training.prose.opening.following.score import Trial


class AgainTest(TestCase):
    """Keep a proposal at the last permitted start separate from a partial one."""

    def test_overlaps(self) -> None:
        """Count repetitions spanning the boundary, including overlapping copies."""
        self.assertTrue(twice((1, 1, 1), 2))
        self.assertFalse(twice((1, 1, 1, 1), 2))
        self.assertEqual(parse("0", active=False).kind(3), "inactive")
        self.assertEqual(Second(1, 6).kind(3), "literal")
        self.assertEqual(Second(1, 5).kind(3), "narrower")
        self.assertEqual(Second(2, 4).kind(1), "wider")
        with self.assertRaises(ValueError):
            parse("0", active=True)

    def test_placement(self) -> None:
        """Count full same-width proposals and require a correct preceding block."""
        prefix = (1, 2, 3, 4, 4, 5, 5, 5, 1, 2, 6, 6)
        answer = (8, 8, 7, 7, 1, 2)
        support = Start(1, 0, 6, 2, 2, 0, 1, 1, 0, 0, 6, 0, 2, 2, 2, 1, 1, 1)
        case = Case(support, prefix[6:], {"again": answer}, active=True)
        trial = Trial(
            case,
            0,
            first=True,
            placed=True,
            correct=True,
            six=True,
            truth=answer,
            clear=True,
            unknown=False,
            unseen=True,
        )
        same = Second(2, 4)
        self.assertEqual(
            list(panels(trial, prefix, same)),
            ["all", "same", "moving", "complete", "complete_clear", "twice"],
        )
        values = Positions()
        values.add(trial, prefix, same)
        values.add(trial._replace(correct=False), prefix, same)
        self.assertEqual((values.n6, values.placed, values.both), (2, 2, 1))
        self.assertEqual((values.advanced, values.shifted, values.immediate), (0, 0, 0))
        self.assertEqual((values.can_reuse, values.proposed, values.reused), (1, 1, 0))
        partial = case._replace(replies={"again": (*answer[:5], 1)})
        self.assertEqual(
            list(panels(trial._replace(case=partial), prefix, Second(2, 5))),
            ["all", "same", "moving"],
        )
