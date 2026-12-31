# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test the exposure-free comparison and its search bound without reading a book."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from itertools import product
from pathlib import Path
from typing import ClassVar, override

from ai.training.corpus.editions.lookup import Ref, Row
from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.unpaired.align.run import compile_cpp, export, inventories
from ai.training.editions.unpaired.align.test_align import LEFT, RIGHT, replay
from ai.training.editions.unpaired.align.uniform.run import METHODS
from ai.training.editions.unpaired.align.uniform.score import adjudicate
from ai.training.editions.unpaired.controls import Inventories
from ai.training.editions.unpaired.recovery import Adjudicator
from ai.training.editions.unpaired.references import Truth


class Uniform(unittest.TestCase):
    """All fixture sizes also trigger verification against the original search."""

    base: ClassVar[Path]
    program: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build one isolated test binary for the different fixtures."""
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.base = Path(temp.name)
        cls.program = compile_cpp(cls.base, Path(__file__).with_name("origins.cpp"))

    def issue(self, name: str, left: tuple[str, ...], right: tuple[str, ...]) -> Path:
        """Recover rows, then verify the exported indices against the recorded paths."""
        out = self.base / name
        x, y = self.base / "a", self.base / "b"
        x.write_text("\n".join(left) + "\n", encoding="utf-8")
        y.write_text("\n".join(right) + "\n", encoding="utf-8")
        a, b, _, _ = inventories(x, y, out)
        subprocess.run(
            [self.program, out / "left.txt", out / "right.txt", out],
            check=True,
            capture_output=True,
        )
        for method in METHODS:
            pairs = export(out, method, a, b)
            positions = {(i, j): p for i, j, p in associations(out / f"{method}.rows")}
            self.assertEqual(pairs, sorted(positions))
            self.assertEqual(positions, replay(out, method, uniform=True), method)
        return out

    def test_no_rare_requirement(self) -> None:
        """The one narrow origin and one frequent origin now suffice."""
        out = self.issue("common", LEFT, RIGHT)
        self.assertIn(
            "oak common\toak common\n", (out / "first.tsv").read_text(encoding="utf-8")
        )
        self.assertIn(
            "red swan !\tblack crow ?\n",
            (out / "second.tsv").read_text(encoding="utf-8"),
        )

    def test_multiplicity(self) -> None:
        """Compete repeated positions, many ties and asymmetric row lengths."""
        left = tuple(" ".join(r) for r in product("abc", repeat=3))
        right = tuple(" ".join(r) for r in product("acb", repeat=4))
        out = self.issue("repeated", (*left, "d c b a", "d c d a"), (*right, "d c b a"))
        pairs = list(associations(out / "first.rows"))
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][2], tuple((k, k) for k in range(4)))

    def test_add_one_word_rows(self) -> None:
        """Extra uses force the denominator control to change partners."""
        anchors = ("oak", "pine", "beech", "willow", "elm")
        left = tuple(f"{w} red {w}top" for w in anchors)
        right = tuple(
            f"{w} {color} {w}top"
            for w, color in zip(
                anchors, ("tan", "tan", "tan", "blue", "blue"), strict=True
            )
        )
        first = self.issue("balanced", left, right)
        extra = self.issue("extra", left, (*right, *(["tan"] * 100)))
        for name in METHODS[:6]:
            self.assertEqual(
                (first / f"{name}.tsv").read_bytes(),
                (extra / f"{name}.tsv").read_bytes(),
            )
            self.assertEqual(
                read(first / f"{name}.words"), read(extra / f"{name}.words")
            )
        self.assertEqual(read(first / "normalized.words"), {("red", "tan")})
        self.assertEqual(read(extra / "normalized.words"), {("red", "blue")})
        self.assertEqual(read(extra / "second.words"), {("red", "tan")})


class Scoring(unittest.TestCase):
    """Exercise the separate lookup with synthetic addresses."""

    @staticmethod
    def example(*, duplicate: bool = False) -> Adjudicator:
        """Use three toy addresses with one change of spelling."""
        data = Inventories(
            [("amber",), ("amber" if duplicate else "green",), ("white",)],
            [("amber",), ("red",), ("white",)],
        )
        rows = [
            Row(i, Ref("GEN", 1, i + 1), {"a": data.left[i], "b": data.right[i]})
            for i in range(3)
        ]
        return Adjudicator(data, Truth(rows, [0, 1, 2], [0, 1, 2]))

    def test_changes(self) -> None:
        """Differentiate gained correct matches from an incorrect match lost."""
        offered = {"first": [(0, 0), (1, 2)], "second": [(1, 1), (2, 2)]}
        links = {"second": {("green", "red")}}
        first, second = adjudicate("toy", self.example(), offered, links)
        self.assertEqual((first.hits, second.hits), (1, 2))
        self.assertEqual((second.gains, second.losses), (2, 1))
        self.assertEqual((second.wrong_gained, second.wrong_lost), (0, 1))
        self.assertEqual((second.n_no_common, second.no_common), (1, 1))
        self.assertEqual((second.n_one_common, second.one_common), (2, 1))
        self.assertEqual((second.n_few_narrow, second.few_narrow), (3, 2))

    def test_repeated(self) -> None:
        """A reciprocal choice cannot involve an ambiguous spelling."""
        auth = self.example(duplicate=True)
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            list(adjudicate("toy", auth, {"first": [(0, 0)]}, {"second": set()}))
