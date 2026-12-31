# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Run without the corpora. Include projection tests when DuckDB is installed."""

from __future__ import annotations

import hashlib
import io
import unittest
from contextlib import ExitStack
from functools import cached_property
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.corpus.descriptions import build
from ai.training.corpus.descriptions.build import (
    Fields,
    Location,
    Table,
    first_prose,
    pair,
    project,
)
from ai.training.corpus.descriptions.entities import overlap
from ai.training.corpus.descriptions.lookup import (
    OFFSET,
    Introductions,
    RawDescriptions,
)
from ai.training.corpus.structured import Shard

TEXT = "Édith writes .\nDo not take this row .\nKites are fun .\nFourth .\nHeld .\n".encode()
UNSEEN = b"Another .\n"
SEAL = hashlib.sha256(TEXT).hexdigest()
ROWS = (
    Fields(Location(11, 88, 0, 2, 0, 2), "Q1", "Édith\u2019s\tdesk\n(blue)."),
    Fields(Location(12, 89, 0, 3, 2, 2), None, "Green Hills"),
    Fields(Location(13, 90, 0, 4, 2, 3), "Q2", None),
    Fields(Location(14, 91, 0, 5, 3, 4), "Q3", "  "),
    Fields(Location(15, 92, 0, 6, 4, 5), "Q4", "Hidden"),
)


class Cohort(unittest.TestCase):
    """Use a missing entity, a protected entity and every type of incomplete row."""

    @cached_property
    def folder(self) -> Path:
        """Create a fresh projection for every test."""
        return Path(self.enterContext(TemporaryDirectory()))

    def prepare(self) -> None:
        """Project an in-memory paragraph stream."""
        stats = pair(
            self.folder, "dev", first_prose(io.BytesIO(TEXT), ROWS, SEAL), {"Q4"}
        )
        self.assertEqual(stats["pages"], 5)
        self.assertEqual(stats["present"], 2)
        self.assertEqual(stats["pairs"], 1)
        self.assertEqual(stats["no_prose"], 1)
        self.assertEqual(stats["null"], 1)
        self.assertEqual(stats["empty"], 1)
        self.assertEqual(stats["held"], 1)
        self.assertEqual(stats["no_entity"], 1)

    def test_selection(self) -> None:
        """A null QID is never equal to another null QID."""
        self.assertEqual(project(ROWS[1], {"Q4"}), ("present", "Green Hills"))
        self.assertEqual(project(ROWS[2], {"Q2"}), ("held", ""))
        self.assertEqual(project(ROWS[4], {"Q4"}), ("held", ""))

    def test_order_of_protection(self) -> None:
        """Give the highest priority split all conflicts, including third copies."""
        for split, ids in (
            ("test", ["Q1", "Q1", "-"]),
            ("dev", ["Q1", "Q2", "-"]),
            ("train", ["Q1", "Q1", "Q2", "Q3", "-"]),
        ):
            (self.folder / f"{split}.entities").write_text(
                "".join(f"{i}\t0\t{key}\n" for i, key in enumerate(ids)),
                encoding="utf-8",
            )
        stats = overlap(self.folder)
        self.assertEqual(stats["test"]["within_repeat"], 1)
        self.assertEqual(stats["dev"]["held_for_test"], 1)
        self.assertEqual(
            stats["train"],
            {
                "pages": 5,
                "missing": 1,
                "distinct": 3,
                "within_repeat": 1,
                "held_for_test": 2,
                "held_for_dev": 1,
            },
        )

    def test_independence(self) -> None:
        """The author may see exactly one side at a time."""
        self.prepare()
        for ext in ("meta", "first.txt", "first.idx"):
            (self.folder / f"dev.{ext}").rename(self.folder / ext)
        with RawDescriptions("dev", self.folder) as data:
            self.assertEqual(len(data), 5)
            self.assertEqual(
                [data.text(i) for i in range(len(data))],
                ["Édith's desk ( blue ) .", "Green Hills", "", "", ""],
            )
            for index in (-1, 5):
                with self.assertRaises(IndexError):
                    data.text(index)
        for ext in ("first.txt", "first.idx"):
            (self.folder / ext).rename(self.folder / f"dev.{ext}")
        for ext in ("txt", "idx"):
            (self.folder / f"dev.{ext}").rename(self.folder / ext)
        with Introductions("dev", self.folder) as prose:
            self.assertEqual(
                [prose.text(i) for i in range(len(prose))],
                ["Édith writes .", "", "Kites are fun .", "Fourth .", ""],
            )

    def test_alignment(self) -> None:
        """Reject shifted ordinals, changed text and incomplete prose."""
        for rows, text in (
            (ROWS[:-1], TEXT),
            (ROWS[1:], TEXT),
            (ROWS, TEXT + UNSEEN),
            (ROWS, TEXT[:-1]),
            (ROWS, TEXT.replace(b"Held", b"Hold")),
        ):
            with self.assertRaises(ValueError):
                list(first_prose(io.BytesIO(text), rows, SEAL))

    def test_bad_index(self) -> None:
        """Boundaries index complete UTF-8 rows only."""
        self.prepare()
        path = self.folder / "dev.idx"
        raw = path.read_bytes()
        path.write_bytes(raw[:-1])
        with self.assertRaises(ValueError):
            RawDescriptions("dev", self.folder)
        path.write_bytes(raw[:8] + OFFSET.pack(1) + raw[16:])
        with (
            RawDescriptions("dev", self.folder) as reader,
            self.assertRaises(ValueError),
        ):
            reader.text(0)
        with self.assertRaises(ValueError):
            Introductions("../dev", self.folder)

    def test_bad_rows(self) -> None:
        """Do not allow an embedded line or accidental extra column."""
        with ExitStack() as stack:
            out = Table(stack, self.folder / "demo")
            for line in (b"a", b"a\nb\n", b"a\tb\n", b"a\r\n"):
                with self.assertRaises(ValueError):
                    out.add(line)

    def test_metadata_only(self) -> None:
        """Ensure protection reads no description column from other splits."""
        with patch.object(build, "rows", return_value=ROWS) as scan:
            self.assertEqual(build.exclusions("test"), set())
            scan.assert_not_called()
            self.assertEqual(build.exclusions("dev"), {"Q1", "Q2", "Q3", "Q4"})
            scan.assert_called_once_with("test", metadata=True)
            scan.reset_mock()
            self.assertEqual(build.exclusions("train"), {"Q1", "Q2", "Q3", "Q4"})
            self.assertEqual(scan.call_count, 2)
            scan.assert_any_call("dev", metadata=True)
            scan.assert_any_call("test", metadata=True)

    @unittest.skipUnless(find_spec("duckdb"), "requires DuckDB")
    def test_physical_row(self) -> None:
        """Resolve distinct revisions of one synthetic page before projecting."""
        path = self.folder / "demo.parquet"
        with import_module("duckdb").connect(config={"threads": "1"}) as db:
            db.execute(
                """
                COPY (SELECT 11 AS identifier,
                    struct_pack(identifier := 86+i) AS version,
                    struct_pack(identifier := 'Q1') AS main_entity, 'word' || i AS description
                    FROM range(3) t(i) ORDER BY i)
                TO ? (FORMAT PARQUET)
                """,
                [str(path)],
            )
        shard = Shard("", "", "", path.stat().st_size, path.name)
        loc = ROWS[0].location
        with (
            patch.object(build.fetch, "RAW", self.folder),
            patch.object(build.fetch, "shards", return_value=[shard]),
            patch.object(build, "locations", return_value=[loc]) as locations,
        ):
            self.assertEqual(list(build.rows("dev")), [Fields(loc, "Q1", "word2")])
            self.assertEqual(
                list(build.rows("test", metadata=True)), [Fields(loc, "Q1", None)]
            )
            locations.return_value = [loc._replace(revision=87)]
            with self.assertRaises(ValueError):
                list(build.rows("train"))
