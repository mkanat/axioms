# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check exact, common-issued, positional and novelty counts."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.write.effects import Trial
from ai.training.descriptions.meaning.write.publish import Selection
from ai.training.descriptions.meaning.write.score import (
    Release,
    compare,
    totals,
)

if TYPE_CHECKING:
    from ai.training.descriptions.meaning.write.score import Results


class TestCounts(unittest.TestCase):
    """Use small known examples including an absent reference and a missing answer."""

    def test_select(self) -> None:
        """Neither the reference spelling nor the success of a reply affects selection."""
        left = ["0\t0\tend\ta", "1\t0\tpass\t", "2\t0\tend\tb"]
        right = ["0\t0\tend\tb", "1\t0\tpass\t", "2\t0\tend\tc"]
        measured = Selection.measure([True, True, False], left, right)
        self.assertEqual(measured, Selection(1, 1))
        self.assertEqual(Selection(1000, 200).ratio, 32)
        self.assertEqual(Selection(999, 200).ratio, 128)
        self.assertEqual(Selection(1000, 199).ratio, 128)

    def test_prompts(self) -> None:
        """Every supplied prefix must be present exactly once and in sequence."""
        ref = Release([(), ("red",), ("blue", "bird")], set(), pilot=False)
        self.assertEqual(
            ref.tails("blank"), {(1, 0): ("red",), (2, 0): ("blue", "bird")}
        )
        self.assertEqual(
            ref.tails("prefix"), {(1, 1): (), (2, 1): ("bird",), (2, 2): ()}
        )
        with TemporaryDirectory() as name:
            fname = Path(name) / "a"
            fname.write_text(
                "1\t1\tend\t\n2\t1\tend\twing\n2\t2\tpass\t\n", encoding="utf-8"
            )
            self.assertEqual(ref.load(fname, "prefix"), {(1, 1): (), (2, 1): ("wing",)})
            fname.write_text("1\t1\tend\t\n2\t1\tend\twing\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                ref.load(fname, "prefix")
            with self.assertRaises(ValueError):
                ref.load(fname, "blank")

    def test_paired(self) -> None:
        """Separate disagreements, common exact replies and advantages in coverage."""
        keys = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
        a, b, c, d, e = keys
        target: Results = {
            a: ("red",),
            b: ("blue", "bird"),
            c: (),
            d: ("bear",),
            e: ("wren",),
        }
        primary: Results = {a: ("red",), b: ("blue", "wing"), c: (), d: ("bear",)}
        control: Results = {a: ("green",), b: ("blue", "bird"), c: (), e: ("wren",)}
        values = compare(target, primary, control)
        for name in (
            "exact_gain",
            "exact_loss",
            "first_gain",
            "left_only_exact",
            "right_only_exact",
            "identical_exact",
        ):
            self.assertEqual(values[name], 1)
        self.assertEqual(values["first_loss"], 0)
        self.assertEqual(values["shared"], 3)

    def test_seen(self) -> None:
        """Novelty applies to the entire description, even for a later cut."""
        refs = Release(
            [("red", "bird"), ("blue", "bird")], {("blue", "bird")}, pilot=False
        )
        targets = refs.tails("prefix")
        result = totals(targets, targets, refs)
        for name in (
            "novel",
            "novel_exact",
            "nonterminal",
            "correct_end",
            "continuous",
        ):
            self.assertEqual(result[name], 2)
        for name in ("issued", "exact", "first"):
            self.assertEqual(result[name], 4)

    def test_primary(self) -> None:
        """A role and an unseen transported word both occur where predicted."""
        row = {
            "x": "stone bay",
            "y": "stonian",
            "q": "0",
            "new": "2",
            "agree": "3",
            "both": "1",
            "votes": "2",
            "donors": "4",
            "edits": "2",
            "varied": "2",
        }
        item = Trial(
            ("stonian", "queld"), ("stonian", "queld"), ("stonian", "mason"), 0, row
        )
        outcomes = item.scores()
        self.assertEqual(outcomes["exact"], 1)
        self.assertEqual(outcomes["role_at"], 1)
        self.assertEqual(outcomes["alternative_at"], 0)
        self.assertEqual(outcomes["unknown_hit"], 1)
        self.assertEqual(outcomes["fixed_hit"], 0)
        scopes = set(item.groups(3, novel=True))
        self.assertTrue(
            {"later", "stage3", "unknown", "verified_changes", "two_sides"} <= scopes
        )

    def test_cut(self) -> None:
        """After a role is revealed only the next unobserved positions count."""
        row = {"x": "hill", "y": "hilic", "other_y": "stonian", "q": "0", "new": "2"}
        item = Trial(("hilic", "queld"), ("queld",), ("guide",), 1, row)
        outcomes = item.scores()
        self.assertEqual(outcomes["role_at"], 0)
        self.assertEqual(outcomes["future_roles"], 0)
        self.assertEqual(outcomes["moves"], 1)
        self.assertEqual(outcomes["unknown_hit"], 1)


if __name__ == "__main__":
    unittest.main()
