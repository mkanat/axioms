# ruff: file-ignore[pytest-unittest-assertion]
"""Small checks for recurring columns, exchanged evidence and constructed tails."""

from __future__ import annotations

import unittest

from ai.training.prose.literal.audit import Reply
from ai.training.prose.partners.agreement import enough, source
from ai.training.prose.partners.agreement_reader import majority
from ai.training.prose.partners.matched import Decision, Pair
from ai.training.prose.partners.matched_score import agreement
from ai.training.prose.partners.records import Donor, Panel, Winner
from ai.training.prose.partners.rejoin import Proposal
from ai.training.prose.partners.rejoin_check import assembled, continued

FIRST = (4, 5, 6, 7, 8, 9)
SECOND = (10, 5, 6, 1, 2, 3)
END = (0,) * 6
ACCEPT = Winner(1, 1, 3, 2, 2, 2, 1, 0)
REJECT = Winner(1, 1, 4, 2, 2, 2, 1, 0)


class Extensions(unittest.TestCase):
    """Check limits where a superficially similar rule makes another decision."""

    def test_majority(self) -> None:
        """A tie, a single page and a single spelling each block the transfer."""
        a = Donor(5, 1, 20, FIRST)
        b = Donor(8, 2, 21, FIRST)
        other = Donor(14, 3, 22, SECOND)
        self.assertTrue(enough(ACCEPT))
        self.assertFalse(enough(ACCEPT, fixed=True))
        self.assertFalse(enough(REJECT))
        self.assertIsNone(majority([a, b, other, other]))
        self.assertIsNone(majority([a, b._replace(page=1), other]))
        self.assertIsNone(majority([a, b._replace(y=20), other]))
        self.assertEqual(majority([a, b, other]), FIRST)
        self.assertEqual(majority([a._replace(words=END), b._replace(words=END)]), END)

    def test_hierarchy(self) -> None:
        """Changing a partner matters only if the broader column was insufficient."""
        literal = Reply(1, 3, 2, 5, 2, 5, 2, 0)
        empty = Decision(0, 0, 0)
        changed = Decision(3, 1, 1)
        panel = Panel(
            0,
            30,
            31,
            3,
            literal,
            literal,
            (END,) * 4,
            (Donor(1, 1, 2, FIRST), Donor(2, 2, 3, SECOND)),
            0,
            2,
            {"any": REJECT, "across": ACCEPT, "known": ACCEPT._replace(column=2)},
            (1, 2),
        )
        control = Pair(32, empty, (changed,), (empty,))
        self.assertEqual(source(panel), "across")
        comparison = agreement(panel, control)
        self.assertEqual(comparison.actual, FIRST)
        self.assertEqual(comparison.control, SECOND)
        panel.votes["any"] = ACCEPT
        self.assertEqual(source(panel), "any")
        self.assertEqual(agreement(panel, control).control, FIRST)
        wider = panel._replace(one=literal._replace(width=2))
        self.assertEqual(source(wider), "one")

    def test_resume(self) -> None:
        """Use the same two signed positions with another intervening word."""
        rows = [
            (*FIRST, 0),
            (*SECOND, 0),
            (11, 3, 5, 6, 8, 9, 10),
        ]
        stitched = (4, 5, 6, 1, 2, 3)
        self.assertEqual(continued(FIRST, rows, "bridge"), Proposal(stitched, 1))
        self.assertEqual(continued(FIRST, rows, "late").words, (4, 5, 6, 8, 9, 10))
        self.assertEqual(continued(END, rows, "bridge"), Proposal(END, 0))
        self.assertEqual(continued(FIRST, rows[:1], "early"), Proposal(FIRST, 0))

    def test_rejoin(self) -> None:
        """Recombine earlier columns into a previously absent continuation."""
        sites = [
            FIRST,
            (4, 5, 6, 11, 12, 13),
            (4, 5, 6, 14, 15, 16),
            SECOND,
            (17, 5, 6, 1, 2, 3),
        ]
        expected = (4, 5, 6, 1, 2, 3)
        self.assertNotIn(expected, sites)
        self.assertEqual(assembled(sites, [], "original"), Proposal(FIRST, 0))
        self.assertEqual(assembled(sites, [], "two").words, expected)
        rows = [(*sites[1], 0)]
        self.assertEqual(assembled(sites, rows, "joint").words, sites[1])
        self.assertEqual(assembled(sites, rows, "shift").words, expected)
        self.assertEqual(assembled([END, END, FIRST], rows, "joint"), Proposal(END, 0))
