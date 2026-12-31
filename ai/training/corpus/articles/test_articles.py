"""Check page filtering, full-text correspondence and local index offsets."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import hashlib
import shutil
import tempfile
import unittest
from collections import Counter
from functools import cached_property
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path

from ai.training.completion import index
from ai.training.corpus import encyclopedia
from ai.training.corpus.articles import coverage, lookup, prepare, verify
from ai.training.corpus.articles.index import audit, build, copy_rows, encode, shards
from ai.training.corpus.articles.overlap import Match

PART = (
    "12\tWater\tWater flows .\tRiver banks\t\tIt flows .\n"
    "23\tDuplicate\tWATER flows .\tMust be excluded .\n"
    "34\tRiver\tRiver banks .\tO\u2019Brien .\n"
    "7\tColours\tColor !\n"
)


class Fixture:
    """Build a duplicate and a line with no tokens."""

    def __init__(self, base: Path) -> None:
        """Use an isolated directory for every test."""
        self.base = base
        self.source = self.base / "leads"
        self.dest = self.base / "full"
        self.source.mkdir()
        self.dest.mkdir()
        for ext, text in (
            ("ids", "12\n34\n7\n"),
            ("titles", "Water\nRiver\nColours\n"),
            ("txt", "Water flows .\nRiver banks .\nColor !\n"),
        ):
            (self.source / f"train.{ext}").write_text(text, encoding="utf-8")
        self.part = prepare.Part(self.base / "pages.parquet", "", self.base, ("train",))
        self.part.spool("train").write_text(PART, encoding="utf-8")
        self.totals = prepare.merge([self.part], self.source, "train", self.dest)
        lookup.build("train", self.dest, self.source)


class Pages(unittest.TestCase):
    """Use tiny row fixtures including the nonascending page IDs."""

    @cached_property
    def local(self) -> Fixture:
        """Discard the entire fixture on exit."""
        return Fixture(Path(self.enterContext(tempfile.TemporaryDirectory())))

    def test_preserve(self) -> None:
        """Keep punctuation, headings and blank token rows in their own places."""
        self.assertEqual(
            prepare.paragraphs("  \n\nA road.\n\nHistory\r\n_\nO\u2019Brien\n"),
            ["A road .", "History", "", "O'Brien"],
        )
        self.assertEqual(
            self.local.totals,
            {"pages": 3, "excluded": 1, "rows": 7, "tokens": 15, "empty": 1},
        )
        self.assertEqual(
            (self.local.dest / "train.ids").read_text(encoding="utf-8"),
            "12\n12\n12\n12\n34\n34\n7\n",
        )
        self.assertEqual(
            (self.local.dest / "train.pages").read_text(encoding="utf-8"),
            "12\t0\t4\tWater\n34\t4\t6\tRiver\n7\t6\t7\tColours\n",
        )

    def test_lookup(self) -> None:
        """Find each page in either run and check cross-page boundaries."""
        a = lookup.Articles("train", self.local.dest)
        first = a.by_id("12")
        last = a.by_id(7)
        self.assertEqual(first, a.by_row(3))
        self.assertEqual(a.at(1), a.by_row(4))
        self.assertEqual(last, a.at(2))
        self.assertEqual(
            a.paragraphs(first), ["Water flows .", "River banks", "", "It flows ."]
        )
        self.assertEqual(a.paragraphs(last), ["Color !"])
        for number in (-1, 7):
            with self.assertRaises(IndexError):
                a.by_row(number)
        with self.assertRaises(KeyError):
            a.by_id("23")
        with self.assertRaises(ValueError):
            a.paragraphs(first._replace(page="24"))

    def test_altered(self) -> None:
        """Reject reordered, truncated, changed or renamed source pages."""
        stage = self.local.part.spool("train")
        for old, new in [
            ("34\t", "99\t"),
            ("34\tRiver", "34\tWrong"),
            ("Water flows", "water flows"),
        ]:
            stage.write_text(PART.replace(old, new), encoding="utf-8")
            with self.assertRaises(ValueError):
                prepare.merge(
                    [self.local.part], self.local.source, "train", self.local.dest
                )
        altered = self.local.dest / "train.ids"
        altered.write_text("23\n" * 7, encoding="utf-8")
        with self.assertRaises(ValueError):
            lookup.build("train", self.local.dest, self.local.source)

    def test_two_numberings(self) -> None:
        """Keep the two article indices' local spellings separate when counting."""
        parts = shards(self.local.dest, 6)
        for item in parts:
            encode(item)
        query = Counter({"water": 3, "river": 5, "!": 7, "other": 11})
        train = coverage.observed((s.directory for s in parts), set(query))
        self.assertEqual(train, {"river": 2, "water": 1, "!": 1})
        types, positions = coverage.coverage(query, train, letters=True)
        self.assertEqual(types, {"all": 3, "1": 2, "2": 1})
        self.assertEqual(positions, {"all": 19, "1": 8, "2": 5})

    def test_passage_check(self) -> None:
        """Detect an incorrect offset or a prematurely shortened repetition."""
        a = lookup.Articles("train", self.local.dest)
        item = Match(2, whole=False, start=1, train_row=3, train_start=1)
        verify.validate(a, "she flows .", item)
        with self.assertRaises(ValueError):
            verify.validate(a, "she flows .", item._replace(train_start=0))
        with self.assertRaises(ValueError):
            verify.validate(a, "she flows .", item._replace(width=1))
        with self.assertRaises(ValueError):
            verify.validate(a, "she flows .", item._replace(whole=True))

    def test_parts(self) -> None:
        """Take whole pages and reproduce the ordinary index byte for byte."""
        parts = shards(self.local.dest, 6)
        self.assertEqual(
            [(s.name, s.first, s.stop, s.pages, s.tokens) for s in parts],
            [("00", 0, 4, 1, 8), ("01", 4, 7, 2, 7)],
        )
        for item in parts:
            path = self.local.base / "piece"
            copy_rows(self.local.dest / "train.txt", item.begin, item.end, path)
            self.assertEqual(item.global_row(0), item.first)
            with self.assertRaises(IndexError):
                item.global_row(item.stop - item.first)
            encode(item)
            ref = self.local.base / f"ref-{item.name}"
            ref.mkdir()
            index.build(path, ref)
            for field in ("text", "counts", "words", "starts"):
                self.assertEqual(
                    (item.directory / field).read_bytes(), (ref / field).read_bytes()
                )
            shutil.copyfile(ref / "positions", item.directory / "positions")
            audit(item)
            with self.assertRaises(ValueError):
                audit(item._replace(pages=item.pages - 1))
        with self.assertRaises(ValueError):
            shards(self.local.dest, 0)

    @unittest.skipUnless(shutil.which("g++"), "Requires a C++20 compiler")
    def test_position_order(self) -> None:
        """Confirm the external position sort on a page with an empty row."""
        item = shards(self.local.dest, 6)[0]
        encode(item)
        ref = self.local.base / "expected"
        ref.mkdir()
        path = self.local.base / "fragment"
        copy_rows(self.local.dest / "train.txt", item.begin, item.end, path)
        index.build(path, ref)
        build([item], 1, sort_only=True)
        self.assertEqual(
            (item.directory / "positions").read_bytes(),
            (ref / "positions").read_bytes(),
        )

    @unittest.skipUnless(find_spec("duckdb"), "Requires the optional Parquet reader")
    def test_extract(self) -> None:
        """Filter by page split before applying the source order and tokenizer."""
        db = import_module("duckdb")
        with db.connect() as con:
            con.execute(
                """COPY (SELECT * FROM (VALUES ('12','Water','Water flows.
A river.'),('708','Dev','This is a held-out row.')) a(id,title,text)) TO $1 (FORMAT PARQUET)""",
                [str(self.local.part.path)],
            )
        sha = hashlib.sha256(self.local.part.path.read_bytes()).hexdigest()
        self.assertEqual(encyclopedia.split("12"), "train")
        self.assertEqual(encyclopedia.split("708"), "dev")
        self.assertEqual(prepare.extract(self.local.part._replace(digest=sha)), 1)
        self.assertEqual(
            self.local.part.spool("train").read_text(encoding="utf-8"),
            "12\tWater\tWater flows .\tA river .\n",
        )
        with self.assertRaises(ValueError):
            prepare.extract(self.local.part)


if __name__ == "__main__":
    unittest.main()
