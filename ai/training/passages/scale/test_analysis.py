"""Check post-scoring comparisons, histories and moving origin widths."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ai.training.completion.index import Index, build
from ai.training.passages.scale.history import Visible, keys
from ai.training.passages.scale.prepare import END
from ai.training.passages.scale.report import Differences, Results, comparison
from ai.training.passages.scale.run import METHODS
from ai.training.passages.scale.steps.repeats import contains, find
from ai.training.passages.scale.steps.width import LIMIT, Local, cycle
from ai.training.passages.scale.ties import Support, alternatives, inspect


class AnalysisTest(unittest.TestCase):
    """Isolate the strength tie and special cases of sequence scoring."""

    def test_strength_ties(self) -> None:
        """One repeated earlier row cannot stand in for two paragraphs."""
        query = ("a", "b", "", "")
        seen = Visible({k for k in keys(query, prefix=True) if all(k)}, any_mass=True)
        seen.add(["a", "b", "x", "a", "b", "x"], 0)
        first = inspect(seen, query, 1)
        self.assertEqual(first, Support((2, 1), one_mass=True, two_rows=False))
        self.assertEqual(alternatives(first, (2, 1), -1, 2), (-1, 2, 2, -1, -1))
        self.assertEqual(alternatives(first, (1, 1), -1, 2), (-1, 2, 2, 2, 2))
        seen.add(["a", "b", "x"], 2)
        self.assertTrue(inspect(seen, query, 10).two_rows)
        seen.add(["a", "b", "z"], 11)
        self.assertEqual(
            inspect(seen, query, 12), Support((2, 1), one_mass=False, two_rows=True)
        )

    def test_credit(self) -> None:
        """Compare exact fractions only after counting every abstention."""
        whole = Results()
        docs = [Results(), Results()]
        changes = Differences()
        for index, before, after in [(0, 0, 2), (1, 2, 3), (1, -1, -2)]:
            codes = [before] * len(METHODS)
            codes[METHODS.index("document")] = after
            whole.add(codes)
            docs[index].add(codes)
            changes.add(before, after)
        self.assertEqual(whole.credits()[METHODS.index("document")], Fraction(5, 6))
        self.assertEqual((changes.gains, changes.losses), (1, 1))
        self.assertEqual(
            comparison(docs, whole, "document"),
            ("11.111111", "20.833333", 1, 0, 1, "-8.333333", "50.000000"),
        )

    def test_cycle(self) -> None:
        """A repeated pair can have a new third origin."""
        prefix = ["x", "a", "b"]
        self.assertEqual(cycle(prefix, ["a", "b"], 2), (2, ("a", "b")))
        self.assertEqual(cycle(prefix, ["a", "b"], 3), (LIMIT + 1, ()))
        self.assertEqual(cycle(prefix, ["a", "b", "a"], 3), (3, ("a", "b")))
        local = Local()
        local.add(["x", "a", "b", "c", "", "a", "b", "d"])
        self.assertEqual(local.triples[("x", "a", "b")], Counter(c=1))
        self.assertNotIn(("", "a", "b"), local.triples)

    def test_window(self) -> None:
        """An observed ending cannot connect two neighboring paragraphs."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            text = root / "train.txt"
            text.write_text("a b c d e\nf g a b c d\n", encoding="utf-8")
            build(text, root / "index")
            index = Index(root / "index")
            self.assertTrue(contains(index, ["b", "c", "d", END]))
            self.assertTrue(contains(index, ["b", "c", "d", "e"]))
            self.assertFalse(contains(index, ["c", "d", "e", "f"]))
            self.assertFalse(contains(index, ["b", "c", "x", "e"]))
            earlier = {0: ["a", "b", "", "d", END]}
            self.assertEqual(find(earlier, ["a", "b", "d"]), -1)
            self.assertEqual(find(earlier, ["d", END]), 0)
