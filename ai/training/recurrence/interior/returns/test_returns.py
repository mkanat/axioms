"""Check signed source displacements and both kinds of variable-width recurrence."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import unittest
from itertools import product
from typing import TYPE_CHECKING

from ai.training.recurrence.interior.request import Request
from ai.training.recurrence.interior.returns.alignment import candidates
from ai.training.recurrence.interior.returns.audit import direct, reference
from ai.training.recurrence.interior.returns.report import Answer, Selection, selected
from ai.training.recurrence.interior.returns.witnesses import Choice
from ai.training.recurrence.interior.returns.write import decide

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq

LETTERS = bytes([0] * 11 + [2, 2, 2, 2] + [0] * 16)
X = (29, 30)
B = (2, 3)
C = (4, 5, 6)


def sample(x: Seq, y: Seq, words: Seq = (12, 1, 2, 3, 4, 5)) -> Choice:
    """Give the same anchor widths to every synthetic pair."""
    visible = (*X, *B, *x, *C)
    q = Request(0, 0, len(visible), 0, 2, 2, 3, 3, 2, 5, 2, 1, visible)
    return Choice(q, 2, 3, 1, 0 if -1 in words else 6, 1, 1, x, y, words)


class Tests(unittest.TestCase):
    """Use direct overlays to test both the choices and the abstentions."""

    def test_new_origin(self) -> None:
        """Neither new edge has to keep the earlier displacement."""
        p = sample((1, 17, 11, 18, 7, 8, 9), (3, 2, 17, 12, 18, 4))
        d = decide(p, list(candidates(p, LETTERS)), LETTERS)
        t = selected(p, d)
        self.assertEqual((t.old, t.run, t.support), (0, 2, 2))
        self.assertEqual(d.output["return"], (11, 1, 2, 3, 4, 5))

    def test_both_sides(self) -> None:
        """Require help from each direction even when a matching word lies far off."""
        a = sample((17, 1, 11, 4, 18), (17, 2, 12, 5, 18))
        d = decide(a, list(candidates(a, LETTERS)), LETTERS)
        r = selected(a, d)
        self.assertEqual((r.old, r.run, r.support), (2, 0, 2))
        self.assertEqual(d.output["return"][0], 11)
        b = sample(a.x, (3, *a.y))
        d = decide(b, list(candidates(b, LETTERS)), LETTERS)
        self.assertEqual((d.output["return"][0], d.output["open"][0]), (12, 11))

    def test_resize(self) -> None:
        """Keep both tokens of a previous X transfer when inserting a shorter word."""
        a = sample((17, 11, 18), (17, 12, 14, 18), (-1, -2, 12, 14, 1, 2, 3, 4, 5))
        d = decide(a, list(candidates(a, LETTERS)), LETTERS)
        self.assertEqual(d.output["return"], (29, 30, 11, 1, 2, 3))
        b = sample((17, 11, 13, 18), (17, 12, 18))
        d = decide(b, list(candidates(b, LETTERS)), LETTERS)
        self.assertEqual(d.output["return"], (11, 13, 1, 2, 3, 4))

    def test_limits(self) -> None:
        """Block an unconfirmed return and a change with no outside evidence."""
        a = sample((11,), (12,))
        self.assertEqual(list(candidates(a, LETTERS)), [])
        b = sample((17, 11, 18), (17, 12, 18), (-1, -2, 0))
        self.assertEqual(list(candidates(b, LETTERS)), [])
        c = sample((17, 11, 18), (17, 12, 18), (1, 1, 1, 1, 1, 12, 0))
        d = decide(c, list(candidates(c, LETTERS)), LETTERS)
        self.assertEqual(d.output["return"][-1], 11)

    def test_first(self) -> None:
        """Select the first changed opportunity before consulting available length."""
        p = sample((17, 11, 18), (17, 12, 18))
        d = decide(p, list(candidates(p, LETTERS)), LETTERS)
        y = (15, *B, *p.y, *C)
        a = Answer(
            p,
            d,
            selected(p, d),
            y,
            (0,),
            0,
            clear=True,
            unseen=False,
            unseen_at_start=31,
        )
        gate = Selection()
        self.assertIn("first", set(gate.groups(a)))
        self.assertNotIn(
            "first", set(gate.groups(a._replace(truth=d.output["return"], n=6)))
        )

    def test_enumeration(self) -> None:
        """Compare full choices on short intervals with repeated spellings."""
        options = [s for n in range(1, 4) for s in product((11, 12, 17), repeat=n)]
        checked = 0
        for x, y in product(options, repeat=2):
            p = sample(x, y, (1, 12, 11, 12, 0))
            fast = list(candidates(p, LETTERS))
            slow = list(direct(p, LETTERS))
            self.assertEqual(sorted(fast), sorted(slow))
            if fast:
                got = decide(p, fast, LETTERS)
                self.assertEqual(got.output, reference(p, slow, LETTERS))
                checked += 1
        self.assertGreater(checked, 500)
