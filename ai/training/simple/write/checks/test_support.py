# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Use repeated gaps with a changed middle, a changed continuation or both."""

from __future__ import annotations

import unittest

from ai.training.simple.write.checks.effects import Proposal
from ai.training.simple.write.checks.replay import Choices, Claim, Pair, recount, screen
from ai.training.simple.write.checks.report import assess
from ai.training.simple.write.checks.support import (
    Case,
    Influence,
    Patterns,
    first,
    gather,
    matching,
    recover,
    select,
)
from ai.training.simple.write.checks.test_replay import pair, training


def examples() -> Patterns:
    """Build the test support directly from small paired texts."""
    train = training()
    table = recount(screen(train), train)
    seen = Patterns(table)
    seen.index(recover(table, train), table)
    return seen


def move(record: Pair) -> Case:
    """Keep first opportunities using the same position ledger schema."""
    data = examples()
    ledger = (
        Proposal("rival2", cl, (cl.d,) * 4) for cl in Choices(data.table).issue(*record)
    )
    cases = list(select(data, [record], ledger, {record.page}))
    return next(c for c in cases if c.key == ("(", ")"))


class Width(unittest.TestCase):
    """Distinguish an observed width from observed interior words."""

    def test_repeated(self) -> None:
        """A repeated pattern contains both the omitted words and the next two."""
        case = move(pair(9, "sings"))
        self.assertIn("known_nonmodal_repeated_pattern", case.groups)
        self.assertIn("known_nonmodal_repeated_gap", case.groups)
        self.assertIn("known_nonmodal_several", case.groups)
        self.assertNotIn("known_nonmodal_new_gap", case.groups)
        changed = move(pair(9, "waits"))
        self.assertIn("known_nonmodal_new_gap", changed.groups)
        self.assertIn("known_nonmodal_repeated_landing", changed.groups)
        self.assertNotIn("known_nonmodal_new_gap_new_landing", changed.groups)

    def test_new(self) -> None:
        """Both the inside and the first proposed word are new at an observed distance."""
        after = ("speaks", "briefly", "to", "the", "visiting", "guest")
        a = ("who", "(", "works", ")", *after)
        case = move(Pair(8, a, ("who", *after)))
        self.assertIn("known_nonmodal_new_gap_new_landing", case.groups)
        self.assertIn("known_nonmodal_both_inside", case.groups)
        self.assertIn("known_nonmodal_alphabetic_author", set(case.cases(set())))
        self.assertTrue(case.outcomes["move"].six)
        self.assertFalse(case.outcomes["fixed"].two)
        self.assertIn("known_nonmodal_once", move(pair(9, "works hard")).groups)
        self.assertEqual(move(pair(9, "works hard all day")).groups, ("all", "unseen"))
        self.assertIn("modal", move(pair(9, "works hardest here")).groups)

    def test_support_changed(self) -> None:
        """Recounting examples must catch both a count error and a width-order error."""
        corpus = training()
        table = recount(screen(corpus), corpus)
        with self.assertRaises(ValueError):
            recover(table, corpus[:-1])
        with self.assertRaises(ValueError):
            recover(table, list(reversed(corpus)))

    def test_bounds(self) -> None:
        """Any earlier width through 64, with a word beyond it, disqualifies a repeated use."""
        key = "a", "b"
        for w, end, expected in (
            (2, "", True),
            (2, "x", False),
            (64, "x", False),
            (65, "x", True),
        ):
            a = tuple("pa" + "q" * (w - 2) + "b" + end)
            self.assertEqual(first(key, 2, a, [(1, 1)]), expected)
            self.assertTrue(first(key, 2, a, [(2, 1)]))


class Contribution(unittest.TestCase):
    """Require exact novelty tests and signed effects for all parts of a comparison."""

    def test_scan(self) -> None:
        """Both sides count as training, and a change of page or side breaks a span."""
        case = move(pair(9, "sings"))._replace(two=tuple("bc"), six=tuple("abcdef"))
        split = Pair(0, tuple("ab"), tuple("cdef"))
        self.assertFalse(matching([case], [split]))
        together = Pair(1, tuple("ab,cdef"), tuple("gh"))
        self.assertEqual(matching([case], [together]), {tuple("abcdef")})
        with_pair = Pair(2, tuple("a"), tuple("bcdef"))
        hits = matching([case], [with_pair, together])
        self.assertEqual(hits, {tuple("abcdef"), tuple("bc")})
        labels = set(case.cases(hits))
        self.assertIn("known_two_seen", labels)
        self.assertIn("known_nonmodal_six_seen", labels)
        self.assertNotIn("known_two_absent", labels)

    def test_deletions(self) -> None:
        """Two keys sharing one right edge can cancel."""
        panel = Influence()
        for page, (x, y, win) in enumerate(
            (("a", "b", True), ("c", "b", False), ("e", "f", True))
        ):
            row = Pair(
                page, ("p", x, y, "z", "t"), ("p", "z", "t") if win else ("p", x, y)
            )
            answers = assess(row, Claim(page, 1, 1, 3, 3, 5, 8, 2, 0))
            panel.record(Case("rival2", page, (x, y), (), answers, (), ()))
        totals = panel.publish()
        self.assertEqual(totals["net_copy"], 1)
        self.assertEqual((totals["key_count"], totals["right_count"]), (3, 2))
        self.assertEqual((totals["key_copy_min"], totals["key_copy_max"]), (0, 2))
        self.assertEqual((totals["right_copy_min"], totals["right_copy_max"]), (0, 1))

    def test_absent(self) -> None:
        """Export zero rows for hard subsets, and detect earlier totals at odds with replay."""
        table = gather([], set(), {})
        self.assertEqual(table["rival2_known_nonmodal_new_gap_new_landing"]["n"], 0)
        with self.assertRaises(ValueError):
            gather([move(pair(9, "sings"))], set(), {})
