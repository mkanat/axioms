"""Check the search over all movements and the separate blind comparisons."""

# ruff: file-ignore[pytest-unittest-assertion]  # Keep the suite dependency-free.

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.discover_movements.any import confirm
from ai.training.discover_movements.any.review import Reading, Trial, packets, sample
from ai.training.discover_movements.any.roles import (
    crosses,
    matched,
    one_source,
    panels,
)
from ai.training.discover_movements.any.score import Rating
from ai.training.discover_movements.any.transfer import (
    Proposal,
    Request,
    Tables,
    lexical,
    substitutions,
)
from ai.training.discover_movements.mine import Aligned, Order

CHANGE = Order((1, 2, 3, 0), (2, 1, 3, 0), "p", "r")


def demo(first: str, second: str) -> Aligned:
    """Supply one possible change without using any punctuation."""
    return Aligned(CHANGE, ((first,), ("z",), tuple(second)))


class AnyTest(unittest.TestCase):
    """Check templates independently of known changes in English."""

    def test_blanks(self) -> None:
        """All shared Collections in both directions are available."""
        m = demo("a", "bc")
        choices = list(substitutions(m))
        self.assertEqual(len(choices), 6)
        for t, x in choices:
            complete = t.fill(x)
            self.assertIn(complete, {m, m.inverse()})
            left, right = t.frame()
            self.assertEqual(complete.rows()[0], left + x + right)

    def test_general(self) -> None:
        """Both fixed and moving Collections admit a replacement of any length."""
        data = Tables([demo("a", "bc"), demo("a", "d"), demo("e", "bc")])
        correct = demo("a", "efg")
        source = correct.rows()[0]
        p = Tables.best(data.alternatives(source))
        self.assertEqual(p, Proposal(correct, 2, 2, 0))
        changed = demo("k", "bc")
        self.assertEqual(
            Tables.best(data.alternatives(changed.rows()[0])),
            Proposal(changed, 0, 2, 2),
        )
        self.assertIsNone(Tables.best(data.alternatives(tuple("kzfp"))))
        self.assertIsNone(Tables.best(data.alternatives(tuple("azfpf"))))

    def test_punctuation(self) -> None:
        """Discard changes in which only punctuation moves past a word."""
        s = Order((1, 2, 3), (2, 1, 3), "", "")
        self.assertFalse(lexical(Aligned(s, (("m", "n"), ("!",), ("x",)))))
        self.assertTrue(lexical(Aligned(s, (("m", "n"), ("h",), ("x",)))))
        self.assertTrue(lexical(demo("k", "y")))

    def test_reading(self) -> None:
        """Give a single grade to coincident outputs and enforce distinct readers."""
        rows = []
        for i in range(10):
            m = demo(str(i), "bc")
            q = Request("a", "b", i, Proposal(m, 2, 2, 1))
            v = {"movement": Reading(m), "adjacent": Reading(m)}
            cut = next(q.proposal.other_cuts())
            v["given"] = Reading(cut)
            rows.append(Trial("ordinary", q, v))
        panels = packets(rows)
        self.assertEqual(len(panels), 6)
        shown = Counter(r.uid() for g in panels.values() for r in g)
        self.assertEqual(len(shown), 20)
        self.assertEqual(set(shown.values()), {2})
        self.assertTrue(Rating(("M", "Q")).usable())
        self.assertFalse(Rating(("M", "Q")).relation())
        self.assertTrue(Rating(("Q", "Q")).relation())
        self.assertFalse(Rating(("U", "U")).usable())

    def test_sampling(self) -> None:
        """Reject an unmatched width, changed index and reuse of the chosen low."""
        items = [
            Request("a", "b", i, Proposal(demo(str(i), "bc"), 2, 10, 1))
            for i in range(66)
        ]
        wide = Request("a", "b", 66, Proposal(demo("u", "bcde"), 2, 2, 1))
        offset = Request("a", "b", 67, Proposal(demo("v", "bc"), 1, 2, 1))
        good = Request("a", "b", 68, Proposal(demo("w", "bc"), 2, 2, 1))
        chosen = sample([*items, wide, offset, good])
        self.assertEqual(len(chosen), 66)
        self.assertEqual(chosen[-2:], [("high", items[64]), ("low", good)])

    def test_roles(self) -> None:
        """Hold both rows' inventories fixed when comparing alternative placements."""
        table = Tables(
            [
                demo("a", "d"),
                demo("a", "e"),
                Aligned(CHANGE, (("f",), ("b",), ("c",))),
                Aligned(CHANGE, (("g",), ("b",), ("c",))),
            ]
        )
        fixed = Request("sample", "1", 1, Proposal(demo("a", "bc"), 2, 2, 0))
        result = one_source(table, fixed)
        self.assertIsNotNone(result)
        if result:
            self.assertEqual(result.fixed, fixed)
            other = result.crossing
            self.assertTrue(crosses(other.proposal))
            self.assertEqual(
                other.proposal.move.rows(), (tuple("azbcp"), tuple("bazcr"))
            )
            self.assertEqual([len(rows) for rows in panels([result]).values()], [1] * 4)
            matched_rows = list(matched([fixed, other._replace(row=2)]))
            self.assertEqual([x.label() for x in matched_rows], ["matched"])
            trial = confirm.available(table, other)
            self.assertEqual(trial.preferred, fixed.proposal)
            readings = confirm.packets([trial])
            self.assertEqual(len(readings), 4)
            self.assertEqual(
                Counter(p.uid() for batch in readings.values() for p in batch),
                dict.fromkeys(trial.choices(), 2),
            )
            self.assertEqual(len(confirm.Trial(other, None).choices()), 1)
