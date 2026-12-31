"""Trace the new word and isolate its two uses on invented short articles."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import override

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus
from ai.training.phrasing.descriptions.align import next_title
from ai.training.phrasing.descriptions.gather import Study
from ai.training.phrasing.descriptions.run import evidence, record
from ai.training.subjects.case import write
from ai.training.subjects.run import Text, query

PROMPT = "The garden Raven Hill was lined by"


class TestDescriptions(unittest.TestCase):
    """The hidden answer occurs in none of the donor lines."""

    @override
    def setUp(self) -> None:
        """Keep sixteen headings separate from the sixteen examples of their use."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        lines = {
            "Raven Hill": "Raven Hill had Marlow .",
            "Marlow": "Other farms used Marlow .",
            "Terza Vale": "A copper mine near Terza Vale mentioned Raven Hill .",
            "Edge": "Near Raven Hill",
            "More": "Terza Vale received an award .",
            "Rare": "filler " * 25000,
        }
        for i in range(16):
            lines[f"Reed{i}"] = f"Reed{i} copper ."
            lines[f"News{i}"] = f"A garden was lined by Reed{i} ."
        source = folder / "train.txt"
        source.write_text("\n".join(lines.values()) + "\n", encoding="utf-8")
        (folder / "train.titles").write_text("\n".join(lines) + "\n", encoding="utf-8")
        build(source, folder / "index")
        write(folder)
        self.book = Corpus(folder)
        self.text = Text(source, self.book)
        self.study = Study(self.book, self.text)

    def test_ending(self) -> None:
        """Use the position after the ending to derive a new opening description."""
        q = self.study.question(PROMPT)
        row = record(q, self.book.table.words)
        self.assertEqual(row["subject"], "raven hill")
        self.assertEqual(row["ending"], "was lined by")
        self.assertEqual(row["added"], "copper")
        self.assertEqual(row["titles"], "16")
        self.assertEqual(row["repeated"], "16")
        self.assertEqual(row["before_word"], "")
        self.assertEqual(row["context"], "garden")
        self.assertEqual(row["direct"], "marlow")
        self.assertEqual(row["described"], "terza vale")
        self.assertEqual(row["score_only"], "marlow")
        self.assertEqual(row["no_reverse"], "marlow")
        choices = {e["title"]: e for e in evidence(q, self.book.table.words)}
        self.assertEqual(choices["terza vale"]["local"], "0")
        self.assertEqual(choices["terza vale"]["direct"], "")
        self.assertEqual(self.study.question(PROMPT), q)

    def test_exclusions(self) -> None:
        """Restrict the donor set again even when its ending was cached."""
        q = self.study.question(PROMPT)
        s, _ = query(self.book, self.text, PROMPT)
        if s is None:
            self.fail("Missing heading")
        prompt = self.book.table.encode(PROMPT.split())
        excluded = {f"reed{i}" for i in range(4)}
        learn = self.study.examples.learn
        result = learn(prompt, q.cues, s, excluded, before=False)
        self.assertEqual(result.used, 12)
        excluded.add("reed4")
        self.assertFalse(learn(prompt, q.cues, s, excluded, before=False).ranked)
        self.assertEqual(learn(prompt, q.cues, s, set(), before=False).used, 16)

    def test_boundary(self) -> None:
        """Preserve name order on both sides and stop at the row boundary."""
        table = self.book.table
        edge = table.starts[4]
        self.assertEqual(
            next_title(self.book, self.text.case, edge, before=False), "terza vale"
        )
        self.assertEqual(
            next_title(self.book, self.text.case, edge - 1, before=True), "raven hill"
        )
        self.assertIsNone(next_title(self.book, self.text.case, edge, before=True))

    def test_missing(self) -> None:
        """A question without any subject abstains even after a successful lookup."""
        self.study.question(PROMPT)
        row = record(self.study.question("Unseen"), self.book.table.words)
        self.assertEqual(row["described"], "")
        self.assertEqual(row["row"], "-1")
