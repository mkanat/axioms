"""Verify the supplementary location experiments with constructed movements."""

# ruff: file-ignore[pytest-unittest-assertion]  # stdlib

from __future__ import annotations

import unittest
from itertools import product
from string import ascii_lowercase

from ai.training.corpus.revisions import audit, controls, locate


class PositionTests(unittest.TestCase):
    """Compare projected columns without revealing the identities of hidden words."""

    def test_change_names(self) -> None:
        """Changing every withheld spelling in a later row leaves the table intact."""
        alphabet = ["".join(word) for word in product(ascii_lowercase, repeat=2)]
        visible = [s for s in alphabet if not controls.withheld(s)][:30]
        x, y = (s for s in [s for s in alphabet if controls.withheld(s)][:2])
        old: controls.Article = [(*visible[:9], x, *visible[9:18])]
        new: controls.Article = [(*visible[18:21], *old[0], y)]
        other = [tuple(y if s == x else x if s == y else s for s in new[0])]
        left = locate.Writer(old, new)
        right = locate.Writer(old, other)
        self.assertEqual(left.y, right.y)
        self.assertEqual(left.answer(0, 9, 0, 0), right.answer(0, 9, 0, 0))
        self.assertEqual(list(locate.questions(old)), [(0, 9)])
        offer = left.answer(0, 9, 0, 0)
        self.assertEqual(offer.options[locate.METHODS.index("word_near")], 12)
        self.assertEqual(offer.options[locate.METHODS.index("triple_agree")], 12)
        self.assertEqual(offer.options[locate.METHODS.index("word_agree")], 12)
        self.assertEqual(offer.strict, 1)
        self.assertEqual(
            list(left.rows.records(0, 0)),
            list(controls.collections(old, new, hide=True)["ordered"].records(0, 0)),
        )
        hit = list(locate.select(audit.Source(0, 0, old, new), iter([offer])))
        missed = list(locate.select(audit.Source(0, 0, old, other), iter([offer])))
        self.assertEqual(hit[0][1].locations, {(0, 12)})
        self.assertEqual(missed[0][1].locations, {(0, 22)})

    def test_no_rescue(self) -> None:
        """An absent hidden symbol still gets an earlier-side question."""
        word = next(w for w in ascii_lowercase if controls.withheld(w))
        old: controls.Article = [(word,)]
        new: controls.Article = [("new",)]
        offer = locate.Writer(old, new).answer(0, 0, 19, 22)
        self.assertEqual(offer.options, (-1,) * len(locate.METHODS))
        self.assertEqual(
            [
                (p, q.locations)
                for p, q, _ in locate.select(
                    audit.Source(19, 22, old, new), iter([offer])
                )
            ],
            [("old", set())],
        )

    def test_conflict(self) -> None:
        """An insertion between the origins invalidates agreement, but retains the interval."""
        proposed = locate.project([(8, 11), (2, 2)], 5, 0)
        self.assertEqual(proposed["left"], 5)
        self.assertEqual(proposed["right"], 8)
        self.assertEqual(proposed["near"], 5)
        self.assertEqual(proposed["agree"], -1)
        self.assertEqual(proposed["column"], 5)
        self.assertEqual(proposed["interval"], 7)
        self.assertEqual(proposed["mirror"], -1)

    def test_distance(self) -> None:
        """Apply the ten-position cutoff to the nearest member of a triple."""
        points = [(4, 4), (5, 12), (26, 26)]
        self.assertEqual(locate.project(points, 15, 1)["far"], 15)
        self.assertEqual(locate.project(points, 15, 1)["far_agree"], 15)
        self.assertEqual(locate.project(points, 15, 0)["far"], 22)
        self.assertEqual(locate.project(points, 15, 0)["far_agree"], -1)

    def test_earlier_movement(self) -> None:
        """Voting can differ from using the nearest origin."""
        points = [(2, 5), (14, 20), (15, 21)]
        proposed = locate.project(points, 4, 0)
        self.assertEqual(proposed["near"], 7)
        self.assertEqual(proposed["column"], 10)
        self.assertEqual(proposed["mirror"], 3)

    def test_no_overlap(self) -> None:
        """Never interpolate across reversed origins."""
        proposed = locate.project([(5, 13), (10, 8)], 8, 0)
        self.assertEqual(proposed["interval"], -1)
        self.assertEqual(proposed["agree"], -1)
