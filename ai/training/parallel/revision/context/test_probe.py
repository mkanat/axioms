"""Check signed positions, group assignment, direction and complete reports."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from fractions import Fraction
from functools import cached_property
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index, build
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.context.probe import (
    Case,
    difference,
    direct,
    interpret,
    resolve,
    signs,
    windows,
)
from ai.training.parallel.revision.context.reader import panel


class Checks(unittest.TestCase):
    """Exercise the position comparisons on legible small rows."""

    @cached_property
    def index(self) -> Index:
        """Two exclusive rows and one in common, with a repeated clue."""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)
        source = path / "train.txt"
        source.write_text("tree wood pipe tree\npipe wood smoke\npipe tree smoke\n")
        build(source, path / "index")
        return Index(path / "index")

    def test_occurrences(self) -> None:
        """A group can support both directions. A common row counts once per side."""
        index = self.index
        noun, a, b, z = index.encode(["pipe", "tree", "smoke", "wood"])
        hits = difference(noun, {(-1, z)}, ({a}, {b}), index)
        self.assertEqual(hits["unique_exact"], 1)
        self.assertEqual(hits["unique_absolute"], 0)
        self.assertEqual(hits["both_exact"], Fraction(1, 2))
        self.assertEqual(hits["unique_near"], 0)
        self.assertEqual(
            direct(index, z, -1, ({a}, {b}))["direct_exact"], Fraction(-1, 4)
        )
        self.assertEqual(sum(len(row) for row in windows(index, noun)), 7)
        self.assertEqual(list(windows(index, -1)), [])

    def test_directions(self) -> None:
        """Reflection and stretching affect independent sets of comparisons."""
        for d in (-5, 5):
            self.assertEqual(set(signs(d, d)), {"exact", "side", "absolute", "near"})
            self.assertEqual(set(signs(d, -d)), {"absolute", "near"})
            self.assertEqual(set(signs(d, 2 * d)), {"side", "near"})
            self.assertEqual(signs(d, -2 * d), ("near",))

    def test_marking(self) -> None:
        """The marker itself contributes no length on either side of the origin."""
        for q in panel().values():
            for second in (False, True):
                text = q.prompt(second=second)
                v = interpret(text, self.index)
                original = tokenize((q.two if second else q.one).casefold())
                j = original.index(q.v if second else q.u)
                self.assertEqual(v.offset, j - original.index(q.noun))
                self.assertEqual(
                    {v.left, v.right}, {q.answer(second=True), q.answer(second=False)}
                )
                raw = text.replace("[", "").replace("]", "")
                unmarked = interpret(raw, self.index)
                self.assertEqual((unmarked.cue, unmarked.offset), (-1, 0))
                self.assertEqual((v.left, v.right), (unmarked.left, unmarked.right))

    def test_empty(self) -> None:
        """Removing all cue evidence leaves a tie."""
        t = Case(
            "pipe",
            "music",
            "chute",
            "a tree",
            "a smoke",
            "A pipe of music.",
            "A pipe of chute.",
        )
        text = t.prompt(second=True)
        a, b, results = resolve(text, self.index)
        self.assertNotEqual(a, b)
        self.assertFalse(any(results.values()))


if __name__ == "__main__":
    unittest.main()
