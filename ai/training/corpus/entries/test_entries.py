# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check zero-based provenance and lookup with invented multilingual records."""

from __future__ import annotations

import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from typing import override

from ai.training.corpus.entries import coverage, index, lookup, prepare, verify


def sample() -> list[bytes]:
    """Make explicit contrasts in assignment, source markers and repeated terms."""
    en = {"lang": "English", "lang_code": "en", "word": "Écho", "pos": "noun"}
    rows = [
        {
            "word": "Écho",
            "lang": "French",
            "lang_code": "fr",
            "translations": [{"lang_code": "en"}],
        },
        {
            **en,
            "forms": [{"form": "Échos", "tags": ["plural"]}],
            "related": [{"word": "écho", "sense": "invented"}],
            "senses": [
                {
                    "glosses": ["first", "second"],
                    "synonyms": [{"word": "hi"}, {"word": "hi"}],
                    "examples": [
                        {
                            "text": "Écho!",
                            "bold_text_offsets": [[0, 4]],
                            "type": "example",
                        }
                    ],
                },
                {
                    "antonyms": [{"word": "bye", "source": "Thesaurus:test"}],
                    "examples": [{"text": "other", "type": "quotation", "ref": "x"}],
                },
            ],
        },
        {"redirect": "Écho", "title": "elsewhere"},
        {
            **en,
            "pos": "verb",
            "source": "thesaurus",
            "senses": [
                {"form_of": [{"word": "target"}], "alt_of": [{"word": "variant"}]}
            ],
        },
        {**en, "original_title": "#x / y", "synonyms": [{"word": "loose"}]},
    ]
    return [(json.dumps(d, ensure_ascii=False) + "\n").encode() for d in rows]


class Lookup(unittest.TestCase):
    """Read an isolated index and check that missing and duplicate labels survive."""

    path: Path = Path()
    rows: tuple[bytes, ...] = ()

    @override
    def setUp(self) -> None:
        """Exercise the real row selector and database builder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name)
        self.rows = tuple(sample())
        self.assertEqual(prepare.extract(self.rows, self.path), (5, 3))
        index.run(self.path)

    def test_provenance(self) -> None:
        """Treat positions as UTF-8 byte offsets and count original source lines."""
        with lookup.connect(self.path) as db:
            self.assertEqual(
                db.execute("SELECT line FROM entries ORDER BY id").fetchall(),
                [(1,), (3,), (4,)],
            )
            for entry, source in enumerate([1, 3, 4]):
                self.assertEqual(lookup.raw(db, entry), json.loads(self.rows[source]))
            self.assertTrue(lookup.url(db, 2).endswith("/%23x_%2F_y#English"))
            self.assertIn("Thesaurus:", lookup.url(db, 1))
            with self.assertRaises(IndexError):
                lookup.raw(db, -1)
            with self.assertRaises(IndexError):
                lookup.url(db, 3)
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM entries")
        with redirect_stdout(io.StringIO()):
            verify.source(self.rows, self.path)
            verify.run("index", self.path)

    def test_scope(self) -> None:
        """Distinguish a whole-entry claim, a repeated claim and marked expansions."""
        with lookup.connect(self.path) as db:
            self.assertEqual(list(lookup.relations(db, head="écho")), [])
            syn = sorted(lookup.relations(db, head="Écho", kind="synonyms"))
            self.assertEqual(
                [(s.sense, s.ordinal, s.local_sense) for s in syn],
                [(0, 0, True), (0, 1, True), (-1, 0, False)],
            )
            self.assertEqual([s.target for s in syn], ["hi", "hi", "loose"])
            self.assertEqual(
                [r.hint for r in lookup.relations(db, kind="related")], ["invented"]
            )
            self.assertEqual(
                [r.target for r in lookup.relations(db) if r.local_sense], ["hi", "hi"]
            )
            self.assertEqual(
                db.execute(
                    "SELECT kind, reference FROM examples ORDER BY sense"
                ).fetchall(),
                [("example", ""), ("quotation", "x")],
            )

    def test_missing(self) -> None:
        """Reject absent indexes, archive changes, incomplete rows and conflicting labels."""
        with (
            self.assertRaises(sqlite3.OperationalError),
            lookup.connect(self.path / "missing"),
        ):
            self.fail()
        with self.assertRaises(ValueError):
            prepare.check(self.path / prepare.ROWS)
        with self.assertRaises(ValueError):
            verify.source(self.rows[:-1], self.path)
        with self.assertRaises(ValueError):
            prepare.extract([self.rows[1].rstrip()], self.path)
        with self.assertRaises(ValueError):
            prepare.extract([self.rows[1].replace(b'"en"', b'"fr"')], self.path)
        with self.assertRaises(ValueError):
            prepare.extract([self.rows[0]], self.path)

    def test_changed_fields(self) -> None:
        """Catch a missing reported mark and a location table with the wrong offsets."""
        with closing(sqlite3.connect(self.path / index.INDEX)) as db, db:
            db.execute("UPDATE relations SET source=''")
        with self.assertRaises(ValueError):
            verify.run("index", self.path)
        (self.path / prepare.ROWS).write_text("1\t3\t4\n")
        with self.assertRaises(ValueError):
            index.run(self.path)


class Scope(unittest.TestCase):
    """Check highlighted usage and quotation contrasts."""

    def test_offsets(self) -> None:
        """A single exact span uses character offsets and retains case."""
        x = coverage.Example(0, "être", 1, "[]", "example", "à être", "", "[[2,6]]")
        self.assertTrue(x.exact())
        self.assertFalse(x._replace(offsets="[[2,7]]").exact())
        self.assertFalse(x._replace(head="Être").exact())
        self.assertFalse(x._replace(offsets="[[2,6],[2,6]]").exact())

    def test_support(self) -> None:
        """Replicating a text or a citation alone does not give independent uses."""
        x = coverage.Example(0, "a", 0, "[]", "example", "a one", "", "[[0,1]]")
        y = x._replace(kind="quotation", source="Book")
        z = y._replace(text="a two")
        self.assertEqual(set(coverage.supports([x, y])), {"example", "quotation"})
        self.assertEqual(
            set(coverage.supports([x, y, z])),
            {"example", "quotation", "both", "two_texts"},
        )
        self.assertIn(
            "two_references", set(coverage.supports([y, z._replace(source="Other")]))
        )
