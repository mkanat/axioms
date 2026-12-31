# ruff: file-ignore[pytest-unittest-assertion]
"""Test intervening intervals, marked positions and genuinely independent requests."""

from __future__ import annotations

import unittest
from collections import Counter
from unittest.mock import patch

from ai.training.editions.write.repeat.roles.pivot.inputs import Block
from ai.training.editions.write.repeat.roles.pivot.origins import (
    Intervals,
    Rows,
    wider,
    winner,
)
from ai.training.editions.write.repeat.roles.pivot.read import packets
from ai.training.editions.write.repeat.verify import issues


def specimen() -> Block:
    """Make all six conditions for a single earlier word."""
    return Block.parse(
        "example01\tYou working at the outdoor registration table, check on the runners before you leave the field for a lunch break.\ton\twhether\tfor\tin bright green shirts\tleavest"
    )


class Prompts(unittest.TestCase):
    """Check changes at the intended positions and the masked assignments."""

    def test_input(self) -> None:
        """Adding four Masses leaves all later reference words in order."""
        block = specimen()
        prompts = list(block.prompts())
        self.assertEqual(block.offset(), 4)
        i = block.pivot()
        self.assertEqual(len(prompts), 6)
        for n, t in enumerate(prompts):
            self.assertFalse(issues(t))
            j = t.source.index("you", 1)
            self.assertEqual(j - i, 4 if n < 3 else 8)
            self.assertEqual(t.source[i], ("on", "whether", "for")[n % 3])
            if n % 3 == 1:
                self.assertEqual(t.singular[j : j + 2], ("thee", "leave"))
            else:
                self.assertEqual(t.singular[j : j + 2], ("thou", "leavest"))
            early, near, *_ = t.cases(n)
            self.assertNotIn(t.source[i], early.q.prefix)
            self.assertEqual(len(near.q.prefix), j)
            if n >= 3:
                v = prompts[n - 3].source
                self.assertEqual(v, t.source[: j - 5] + t.source[j - 1 :])

    def test_mask(self) -> None:
        """Keep all six versions of a single sentence in different reading sessions."""
        b = specimen()
        blocks = [b._replace(key=f"x{n:02}", x=(*b.x, str(n))) for n in range(1, 73)]
        with patch(
            "ai.training.editions.write.repeat.roles.pivot.read.all_blocks",
            return_value=blocks,
        ):
            rows = packets()
        self.assertEqual(len({p.file for p in rows}), 36)
        self.assertEqual(len({p.file for p in rows if p.key.startswith("x03")}), 12)


class Distances(unittest.TestCase):
    """Keep a common form, its alternate, and the role of each earlier word separate."""

    @staticmethod
    def table() -> Intervals:
        """Supply no grammatical labels, using two arbitrary groups and interval lengths."""
        t = Intervals({"m": 0, "n": 1})
        for p in ("a", "b", "c", "d"):
            t.adjacent[p][int(p in {"a", "c"})] += 2
        for _ in range(2):
            t.enter(("a", "e", "f", "x"), 3, "m")
            t.enter(("b", "e", "f", "g", "x"), 4, "n")
            t.enter(("c", "e", "f", "g", "h", "x"), 5, "m")
            t.enter(("d", "e", "f", "g", "h", "i", "x"), 6, "n")
        return t

    def test_new_distance(self) -> None:
        """Direct and aligned votes use distinct evidence across a moved endpoint."""
        x = ("x", "c", "e", "f", "g", "h", "i", "j", "x")
        decisions, cut = self.table().infer(x, 0, 8, 1)
        self.assertIsNotNone(cut)
        self.assertEqual(decisions["scan"], 0)
        self.assertEqual(decisions["withheld"], 0)
        self.assertEqual(decisions["inside"], -1)
        self.assertEqual(decisions["exact"], -1)
        self.assertEqual(decisions["reverse"], -1)
        x = ("x", "d", *x[2:])
        self.assertEqual(self.table().infer(x, 0, 8, 1)[0]["scan"], 1)

    def test_marked(self) -> None:
        """Moving the given mark must leave all unmarked decisions unchanged."""
        x = ("x", "c", "e", "f", "d", "e", "g", "x")
        u, k = self.table().infer(x, 0, 7, 1)
        v, z = self.table().infer(x, 0, 7, 4)
        self.assertEqual(k, z)
        self.assertEqual(u["hint"], 0)
        self.assertEqual(v["hint"], 1)
        self.assertEqual(u["first"], 0)
        self.assertEqual(u["scan"], 1)
        self.assertEqual(
            {k: v for k, v in u.items() if not k.startswith("hint")},
            {k: v for k, v in v.items() if not k.startswith("hint")},
        )

    def test_pair_counts(self) -> None:
        """Requiring different observed forms can disagree with separate majorities."""
        t = Rows({0: Counter({0: 8, 1: 2}), 1: Counter({0: 9, 1: 6})})
        self.assertEqual(winner(t.counts[1]), 0)
        self.assertEqual(t.distinct(1), 1)
        t.counts[0][1] = 8
        t.counts[1][0] = 6
        self.assertEqual(t.distinct(1), -1)

    def test_order(self) -> None:
        """Only the earlier side gets additional positions."""
        v = wider(tuple("xabcdefghij"), tuple("ABCDEFGHIJKL"), 0, 12)
        self.assertEqual(v[-10], "C")
        self.assertEqual(v[6], "f")
        self.assertNotIn(7, v)
        self.assertNotIn(-11, v)


if __name__ == "__main__":
    unittest.main()
