# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the distinction between first eligible and first selected positions."""

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.simple.write.checks.effects import Proposal, score
from ai.training.simple.write.checks.replay import Choices, Claim, Pair, Votes
from ai.training.simple.write.checks.returns import (
    History,
    Questions,
    direction,
    earlier,
    tabulate,
    width,
)


class Openings(unittest.TestCase):
    """Use only positions that have arrived."""

    def test_direction(self) -> None:
        """A return to the same position is nonpositive movement."""
        self.assertEqual(direction(None, 2, 3), "direction_initial")
        for u, wanted in enumerate(("nonpositive", "slower", "equal", "faster"), 4):
            self.assertEqual(direction((1, 4), 3, u), f"direction_{wanted}")
        self.assertEqual(direction((1, 4), 3, 2), "direction_nonpositive")

    def test_overlap(self) -> None:
        """Two identical adjacent words can be the first two of several identical words."""
        self.assertEqual(width(tuple("aa"), tuple("aaaa"), 3), (2, 3))
        self.assertEqual(width(tuple("xaa"), tuple("xaaab"), 3), (3, 1))
        with self.assertRaises(ValueError):
            width(("a",), ("x",), 1)

    def test_last_answer(self) -> None:
        """Previous answers need both positions visible, even when a source has ended."""
        old = Claim(0, 1, 1, 3, 2, 3, 3, 2, 0)
        source = tuple("pabxy")
        for row, kind in (
            ("px", "unresolved"),
            ("pxy", "move"),
            ("pab", "copy"),
            ("paz", "other"),
        ):
            self.assertEqual(earlier(old, tuple(row), source), f"previous_{kind}")
        self.assertEqual(earlier(old, tuple("pab"), tuple("pabab")), "previous_both")

    def test_return(self) -> None:
        """The proposed landing word can have been seen before returning to an earlier origin."""
        h = History()
        key = "a", "b"
        old = Claim(0, 1, 1, 3, 2, 3, 3, 2, 1)
        h.add(key, old)
        h.step(1, 1, {key: 3})
        h.step(2, 4, {})
        now = old._replace(cut=3)
        groups = set(h.labels(key, now, tuple("pxp"), tuple("pabxy")))
        self.assertTrue(
            {
                "repeat_eligible",
                "repeat_key_same_origin",
                "later_aligned_landing",
                "later_behind",
                "later_realigned_origin",
                "direction_nonpositive",
            }
            <= groups
        )


class Exposure(unittest.TestCase):
    """An opportunity that loses still counts in training."""

    def test_shadow(self) -> None:
        """The first selected application of a key can arrive after its first opportunity."""
        weaker = Votes(6, Counter({2: 3, 3: 1}))
        stronger = Votes(6, Counter({3: 3, 4: 2}))
        table = {("a", "b"): weaker, ("a", "c"): stronger}
        pair = Pair(4, tuple("pabcqabzk"), tuple("pqzk"))
        answers = [
            Proposal("rival2", item, (item.d,) * 4)
            for item in Choices(table).issue(*pair)
        ]
        self.assertEqual([p.claim.d for p in answers], [4, 7])
        data = [Pair(0, (), ()), pair, Pair(5, tuple("xx"), tuple("xx"))]
        earlier_counts = score(table, data, answers).summary()["rival2"]
        replay = tabulate({"rival2": table}, data, answers, {4})
        sections = replay["rival2"].export(earlier_counts)
        self.assertEqual(sections["first_key"]["n"], 2)
        self.assertEqual(sections["first_eligible"]["n"], 1)
        self.assertEqual(sections["repeat_eligible"]["net_copy"], 1)
        self.assertEqual(sections["first_eligible_clean"]["net_copy"], 0)
        self.assertNotIn("first_eligible_without_largest", sections)
        self.assertEqual(
            sections["first_eligible"]["literal"],
            sections["first_eligible"]["with_move"],
        )
        self.assertEqual(sections["previous_unresolved"]["n"], 1)
        with self.assertRaises(ValueError):
            Questions(table).visit(pair, {}, clean=True)

    def test_empty(self) -> None:
        """An empty cohort of proposals still has ordinary literal answers."""
        pair = Pair(1, tuple("abc"), tuple("abc"))
        prior = score({}, [pair], ()).summary()["all2"]
        replay = tabulate({"all2": {}}, [pair], (), set())
        self.assertEqual(prior["literal"], 1)
        self.assertEqual(replay["all2"].export(prior), {})
