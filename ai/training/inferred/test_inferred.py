"""Test both original readers without any title file in the source corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from ai.training.boundaries.run import Boundary, predictions
from ai.training.completion.index import build
from ai.training.definitions.run import Corpus, propose
from ai.training.inferred.audit import direct
from ai.training.inferred.collisions import resolve
from ai.training.inferred.compare import marker, mentions
from ai.training.inferred.context import alternatives, choose, replace
from ai.training.inferred.prepare import openings, prepare
from ai.training.inferred.shapes import shapes
from ai.training.subjects.case import write
from ai.training.subjects.run import Text
from ai.training.subjects.study import response


class TestInferred(unittest.TestCase):
    """Keep source Masses and row numbers unchanged in every condition."""

    @override
    def setUp(self) -> None:
        """Give one repeated name to three articles."""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        rows = [f"Name{i} v bright ." for i in range(65)]
        rows[1:5] = [
            "Kin v branch of Dawn Kin Kin .",
            "Kin v dim .",
            "Kin v cool .",
            "Dawn v red .",
        ]
        source = self.root / "train.txt"
        source.write_text("\n".join(rows) + "\n", encoding="utf-8")
        with redirect_stdout(StringIO()):
            build(source, self.root / "index")
            write(self.root)
            prepare(self.root, self.root)
        self.folder = self.root / "edge"
        self.book = Corpus(self.folder)
        self.text = Text(self.folder / "train.txt", self.book)

    def test_transfer(self) -> None:
        """Feed the same original article to both ranking procedures."""
        self.assertFalse((self.root / "train.titles").exists())
        self.assertEqual(self.book.names[1], "kin")
        self.assertEqual(self.text.row(3), ["Kin", "v", "cool", "."])
        prompt = "bright branch of Dawn"
        answer = propose(self.book, prompt).answers["combined"]
        winner, replies = direct(self.book, list[str](prompt.split()), answer[0])
        self.assertEqual(answer, replies)
        self.assertEqual(self.book.names[winner], answer[0])

    def test_rotation(self) -> None:
        """Rotate whole rows, including empty ones, with no inventory change."""
        names = self.book.names
        rotated = Corpus(self.root / "rotated")
        self.assertEqual(rotated.names, names[32:] + names[:32])
        self.assertEqual(self.book.pages.keys(), rotated.pages.keys())

    def test_posthoc(self) -> None:
        """Use a separate aligned source title file only after prediction."""
        labels = (self.folder / "train.titles").read_text(encoding="utf-8")
        (self.root / "train.titles").write_text(labels, encoding="utf-8")
        scores = shapes(self.root, self.root)
        self.assertEqual(scores["all"]["rows"], 65)
        self.assertEqual(scores["v"]["full"], 64)
        self.assertEqual(scores["bright"]["full"], 1)
        self.assertEqual(scores["width 1"]["eligible"], 65)
        self.assertEqual(scores["all"]["rotated matches"], 0)

    def test_conflict(self) -> None:
        """Use repeated positions to choose a different source for the same name."""
        before = self.book.names.copy()
        self.assertEqual(self.book.pages["kin"], 3)
        self.assertEqual(self.text.distinct["Kin"], 2)
        with redirect_stdout(StringIO()):
            resolve("repeat", self.book, self.folder, self.text)
        self.assertEqual(self.book.pages["kin"], 1)
        self.assertEqual(self.text.distinct["Kin"], 1)
        self.assertEqual(self.book.names, before)
        result = response(self.book, self.text, "Kin branch of")
        self.assertEqual(result["primary"], "dawn")
        self.assertEqual(result["switch"], "1")

    def test_single(self) -> None:
        """Keep one supported lead for each candidate spelling."""
        before = set(self.book.pages)
        with redirect_stdout(StringIO()):
            resolve("single", self.book, self.folder, self.text)
        self.assertEqual(self.book.names[1:4], ["kin", "", ""])
        self.assertEqual(set(self.book.pages), before)
        self.assertEqual(self.text.distinct, {})

    def test_other_origins(self) -> None:
        """Change the subject row for just one prompt and restore the map."""
        prompt = "Kin branch of"
        base = {"prompt": prompt, **response(self.book, self.text, prompt)}
        row = choose(self.book, base, [1, 2, 3])
        self.assertEqual(row, 1)
        result = replace(self.book, self.text, base, row)
        self.assertEqual(result["primary"], "dawn")
        self.assertEqual(result["combined"], base["combined"])
        self.assertEqual(self.text.distinct["Kin"], 2)

    def test_same_literal(self) -> None:
        """Suppress a redundant literal override and preserve genuine variants."""
        prompt = "Kin branch of"
        base = {"prompt": prompt, **response(self.book, self.text, prompt)}
        self.assertEqual(base["row"], "2")
        for spelling, expected in [("Kin", "3"), ("KIN", "2")]:
            results = alternatives(self.book, self.text, base, [1, 2, 3], {3: spelling})
            self.assertEqual(results["folded"]["row"], "3")
            self.assertEqual(results["matched"]["row"], expected)
            self.assertEqual(results["context"]["row"], "1")
            self.assertEqual(self.text.distinct["Kin"], 2)

    def test_marker_tie(self) -> None:
        """Preserve the original assignment when all markers match."""
        with redirect_stdout(StringIO()):
            resolve("pivot", self.book, self.folder, self.text)
        self.assertEqual(self.book.pages["kin"], 3)
        self.assertEqual(self.text.distinct["Kin"], 2)

    def test_cut(self) -> None:
        """Check the five streamed variants against the title discovery study."""
        main = Boundary("p", frozenset({"b"}))
        more = Boundary("p", frozenset({"b", "("}))
        for row in ("P Qu a ( X ) b y", "M b", "L Z R", "P"):
            words = list[str](row.split())
            spans = predictions(words, {"edge": main, "eight": more})
            for key, value in openings(words, main, more).items():
                self.assertEqual(value, spans[key].text(words))

    def test_position(self) -> None:
        """Use complete Collections inside the horizon."""
        self.assertTrue(mentions("a B c d", "b c"))
        self.assertFalse(mentions("a B cd", "b c"))
        self.assertFalse(mentions("a " * 159 + "B c", "b c"))
        self.assertEqual(marker("A B c d", "B c"), "d")
