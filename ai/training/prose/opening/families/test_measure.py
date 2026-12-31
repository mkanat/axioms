# ruff: file-ignore[pytest-unittest-assertion]
"""Check first opportunities, repeated groups, tied removals and sparse panels."""

from __future__ import annotations

from unittest import TestCase

from ai.training.prose.opening.families.measure import (
    KEYS,
    Switch,
    Tally,
    grouped,
    half,
    remaining,
)


class GroupTest(TestCase):
    """Use a first group whose earliest switch is followed by End."""

    def test_first(self) -> None:
        """Cover four articles, three frames and two distinct initial pairs."""
        base = Switch(
            7,
            4,
            1,
            0,
            first=True,
            clear=True,
            returns=True,
            six=True,
            unseen=True,
            change=1,
        )
        cases = [
            base._replace(donor=0, returns=False, six=False, unseen=False, change=0),
            base,
            base._replace(
                frame=3, donor=2, page=1, returns=False, unseen=False, change=-1
            ),
            base._replace(pair=9, frame=6, donor=2, page=2, unseen=False),
            base._replace(page=2, first=False),
            base._replace(page=3, first=False, returns=False, unseen=False, change=0),
        ]
        s, groups = grouped(sorted(cases, key=KEYS["frame"]), "frame", "all")
        self.assertEqual(s.all_cuts.fields(), (6, 5, 3, 1, 2, 2))
        self.assertEqual(s.first.fields(), (3, 2, 1, 1, 0, 0))
        self.assertEqual(s.per_article.fields(), (5, 4, 2, 1, 1, 1))
        self.assertEqual((s.up, s.down, s.novel), (2, 1, 1))
        self.assertEqual(groups[4].fields(), (4, 3, 2, 0, 2, 2))
        new, _ = grouped(sorted(cases, key=KEYS["pair"]), "pair", "return")
        self.assertEqual(new.first.fields(), (2, 2, 2, 0, 1, 1))

    def test_removed(self) -> None:
        """Drop the busiest, most helpful and earliest of tied groups."""
        groups = {
            1: Tally(3, 3, 0, 3),
            8: Tally(3, 2, 2, 0),
            2: Tally(2, 2, 1, 0, 1, 1),
        }
        self.assertEqual(dict(remaining(groups, "switches"))[1].wins, 3)
        self.assertEqual(dict(remaining(groups, "net"))[1].wins, 1)
        self.assertEqual(dict(remaining(groups, "novel"))[1].wins, 2)
        self.assertEqual(dict(remaining(groups, "novel"))[3], Tally())
        self.assertEqual(dict(remaining({}, "net")), {0: Tally()})

    def test_half(self) -> None:
        """Round up the required total and handle no gains explicitly."""
        self.assertEqual(half([]), 0)
        self.assertEqual(half([0, 0, 0]), 0)
        self.assertEqual(half([2, 2, 2]), 2)
        self.assertEqual(half([3, 7, 4]), 1)
        self.assertEqual(half([1, 2, 2]), 2)
