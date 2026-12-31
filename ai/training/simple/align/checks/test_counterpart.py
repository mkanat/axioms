# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the score check on planted linked and excluded alternatives."""

from __future__ import annotations

import io
import shutil
import unittest
from contextlib import redirect_stdout
from functools import cached_property
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.align import ledger, prepare, score
from ai.training.simple.align.checks.counterpart import (
    SCORES,
    Admission,
    audit_links,
)
from ai.training.simple.align.checks.ground import Passage
from ai.training.simple.align.checks.spelling import Source
from ai.training.simple.align.checks.test_ground import fixture


class WholeCohort(unittest.TestCase):
    """Use a temporary paired collection containing blanks, ties and a cutoff event."""

    corpus: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Make unpublished questions with results from the production implementation."""
        cls.corpus = Path(cls.enterClassContext(TemporaryDirectory()))
        fixture(cls.corpus)
        work = cls.corpus / "align"
        folder = prepare.prepare("dev", cls.corpus, work)
        prepare.write(folder, prepare.compile_program("match", work))
        ledger.export("dev", work)
        score.run("dev", cls.corpus, work)

    @cached_property
    def data(self) -> Path:
        """Give each mutation a separate working directory."""
        root = Path(self.enterContext(TemporaryDirectory()))
        return shutil.copytree(self.corpus, root / "data")

    @property
    def folder(self) -> Path:
        """The small collection's scoring directory."""
        return self.data / "align" / "dev"

    def test_coverage(self) -> None:
        """A pair can exclude itself by adding a 65th occurrence in either edition."""
        with redirect_stdout(io.StringIO()):
            full = audit_links("dev", self.data)
            chunked = audit_links("dev", self.data, capacity=1)
        self.assertEqual(full, chunked)
        self.assertEqual(
            full[("visible", "same")],
            Admission(3, 3, 3, 2, 3, 2, 0, 1, 1),
        )
        self.assertEqual(full[("hidden", "same")].full, 1)

    def test_other_incoming(self) -> None:
        """Other new comparisons can close a route even with one observation omitted."""
        a = Admission()
        row = Passage(("tree",), hidden=False)
        values = a.scores(row, row, {("tree",): [66, 1, 63, 0]}, incoming=True)
        self.assertFalse(any(values))
        self.assertEqual(a.closed_by_others, 1)
        self.assertEqual(a.closed_by_self, 0)

    def test_wrong_key(self) -> None:
        """Detect a transposition of two otherwise consistent IDs."""
        path = self.folder / "key" / "answers"
        lines = path.read_text(encoding="ascii").splitlines(keepends=True)
        lines[0], lines[1] = lines[1], lines[0]
        path.write_text("".join(lines), encoding="ascii")
        with self.assertRaisesRegex(ValueError, "Inconsistent correspondence"):
            audit_links("dev", self.data)

    def test_wrong_score(self) -> None:
        """The audit must compare even the zero scores of unavailable articles."""
        source = Source(self.data, "dev", "simple")
        path = self.folder / "key" / "visible.truth"
        with path.open("r+b") as f:
            f.seek(SCORES.size * source.index[source.train])
            f.write(b"\x01")
        with (
            redirect_stdout(io.StringIO()),
            self.assertRaisesRegex(ValueError, "Counterpart scores"),
        ):
            audit_links("dev", self.data)

    def test_wrong_credit(self) -> None:
        """A small change in a reported credit must be visible."""
        path = self.folder / "report.tsv"
        text = path.read_text(encoding="utf-8").splitlines()
        header = text[0].split("\t")
        column = header.index("split_credit")
        index = next(i for i, value in enumerate(text) if "\tall\t" in value)
        row = text[index].split("\t")
        row[column] = str(float(row[column]) + 0.000002)
        text[index] = "\t".join(row)
        path.write_text("\n".join(text) + "\n", encoding="utf-8")
        with (
            redirect_stdout(io.StringIO()),
            self.assertRaisesRegex(ValueError, "split_credit"),
        ):
            audit_links("dev", self.data)
