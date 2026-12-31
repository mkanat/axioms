# ruff: file-ignore[pytest-unittest-assertion]
"""Check the reference-only comparisons using examples with multiple placements."""

from __future__ import annotations

import unittest

from ai.training.prose.opening.compare import Earlier, Group, Panels, Placement, trim
from ai.training.prose.opening.ledger import Decision, Stats, Vote


def trial() -> Panels:
    """Create one successful transfer in a later paragraph."""
    chosen = Vote(2, 0, 3)
    group = Stats(3, 3, 3)
    d = Decision(
        55,
        9,
        13,
        3,
        3,
        2,
        2,
        3,
        group,
        chosen,
        0,
        6,
        10,
        group,
        chosen,
        chosen,
        chosen,
        chosen,
    )
    correct = (4, 5, 4, 5, 6, 7)
    return Panels(
        d,
        10,
        2,
        3,
        first=False,
        previous=False,
        clear=True,
        novel=True,
        opening=(4, 5, 6),
        fresh=True,
        unknown=False,
        answers={"primary": correct, "one": (4, 5, 4, 6, 7, 8)},
        truth=correct,
    )


class Checks(unittest.TestCase):
    """Verify placement windows and exclusions independently."""

    def test_end(self) -> None:
        """The sixth position may be a word or End."""
        self.assertEqual(trim((1, 2, 3, 4, 5, 6, 0)), (1, 2, 3, 4, 5, 6))
        self.assertEqual(trim((1, 2, 3, 4, 5, 0, 8)), (1, 2, 3, 4, 5, 0))
        self.assertEqual(trim((0, 1, 2, 3)), (0,))

    def test_multiple(self) -> None:
        """Two of five possible starts work and the proposed start is one of them."""
        t = trial()
        s = Placement()
        s.add(t)
        self.assertEqual(s.counts(), (1, 1, 1, 1, 1, 0, 0, 24, 1))
        s.add(t._replace(truth=(4, 5, 4, 5, 6, 0)))
        self.assertEqual(s.counts(), (1, 1, 1, 1, 1, 0, 0, 24, 1))

    def test_selection(self) -> None:
        """An early End still uses up the first proposed return per article."""
        t = trial()
        before = t._replace(truth=(0,))
        tracker = Earlier()
        self.assertIn("first_page", list(tracker.positions(before)))
        self.assertNotIn("first_page", list(tracker.positions(t)))
        self.assertIn("first_switch", dict(tracker.comparisons(before)))
        self.assertNotIn("first_switch", dict(tracker.comparisons(t)))
        late = t._replace(h=5)
        self.assertTrue(late.returned())
        self.assertFalse(late.fits())
        self.assertEqual(list(tracker.positions(late)), [])

    def test_pairs(self) -> None:
        """Opposite effects on one page should leave no net article change."""
        t = trial()
        inverse = t._replace(truth=t.answers["one"])
        panel = Group()
        for item in (t, inverse):
            panel.add(item, ("one", "primary"))
        self.assertEqual(panel.pages, 1)
        self.assertEqual(
            panel.scores[("one", "primary")].counts(), (2, 2, 2, 1, 1, 2, 1, 1, 0, 0)
        )
