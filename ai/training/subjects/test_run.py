"""Check the name, change of origin and controls on a five-row corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import override

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus
from ai.training.subjects.ask import explain
from ai.training.subjects.case import write
from ai.training.subjects.run import Text, fit, query, select
from ai.training.subjects.study import response

ROWS = [
    "York lies beside Marlow and Santa Cruz .",
    "Boats arrive at the port of Santa Cruz .",
    "Marlow on the shore of Marlow .",
    "Today at York . The fog .",
    "YorK of port .",
]


class TestSubjects(unittest.TestCase):
    """The title and the two-word ending come from different rows."""

    @override
    def setUp(self) -> None:
        """Create a small index and count word-initial forms outside Start."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        source = folder / "train.txt"
        source.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        (folder / "train.titles").write_text(
            "York\nSanta Cruz\nMarlow\nFog\nYorK\n", encoding="utf-8"
        )
        build(source, folder / "index")
        write(folder)
        self.book = Corpus(folder)
        self.text = Text(source, self.book)

    def test_counts(self) -> None:
        """An initial after a period is also at Start."""
        self.assertEqual(self.text.row(1), ROWS[1].split())
        ids = self.book.table.ids
        self.assertEqual(self.text.case[ids["the"]], -2)
        self.assertEqual(self.text.case[ids["york"]], 1)

    def test_direction(self) -> None:
        """Compare the suffix and its exact reflection around the whole answer."""
        table = self.book.table
        prefix = table.encode(["port", "of"])
        self.assertEqual(fit(table, prefix, table.encode(["York"]), reflected=True), 2)
        self.assertEqual(
            fit(table, prefix, table.encode(["Santa", "Cruz"]), reflected=False), 2
        )
        self.assertEqual(
            fit(table, prefix, table.encode(["Santa", "Cruz"]), reflected=True), 0
        )

    def test_change(self) -> None:
        """Let the two final positions overturn the earlier candidate."""
        prompt = "York port of"
        self.assertEqual(self.book.pages["york"], 4)
        focus, choices = query(self.book, self.text, prompt)
        if focus is None:
            self.fail("No title identified")
        self.assertEqual(focus.row, 0)
        self.assertEqual(select(choices)["first"].title, "marlow")
        self.assertEqual(select(choices)["after"].title, "santa cruz")
        result = response(self.book, self.text, prompt)
        self.assertEqual(result["primary"], "santa cruz")
        self.assertEqual(result["local"], "0")
        self.assertEqual(result["switch"], "1")
        self.assertEqual(response(self.book, self.text, "york port of")["switch"], "0")
        self.assertEqual(response(self.book, self.text, "unseen")["primary"], "")

    def test_sources(self) -> None:
        """Trace an answer to the two different pieces of training evidence."""
        lines = explain(self.book, self.text, "York port of")
        self.assertEqual(lines[0], "York port of [santa cruz]")
        self.assertIn("row 0", lines[1])
        self.assertIn("[santa cruz]", lines[2])
        self.assertEqual(lines[3], "Placement in row 1 at 4  port of santa cruz")
        self.assertEqual(
            explain(self.book, self.text, "unseen"), ["unseen [no proposal]"]
        )
        self.assertIn("Title from row", explain(self.book, self.text, "shore")[1])
