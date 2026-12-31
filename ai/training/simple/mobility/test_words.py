# ruff: file-ignore[pytest-unittest-assertion]
"""Synthetic checks for incomplete spellings, sense flags and directional conflicts."""

from __future__ import annotations

import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.entries.markup.scan import Link
from ai.training.simple.mobility.lexical import Matched, inventory
from ai.training.simple.mobility.words import collect, literal


class TestReferences(unittest.TestCase):
    """Use an invented database with explicit disagreements and absent headwords."""

    def test_read(self) -> None:
        """Never convert a marked or folded hit into an unmarked local fact."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        db = self.enterContext(closing(sqlite3.connect(":memory:")))
        db.executescript("""
        CREATE TABLE entries (id INTEGER PRIMARY KEY,head TEXT,source TEXT);
        CREATE TABLE relations(entry INTEGER,sense INTEGER,ordinal INTEGER,kind TEXT,target TEXT,source TEXT);
        INSERT INTO entries VALUES (1,'x',''), (2,'y',''), (3,'Q',''), (4,'w','other');
        INSERT INTO relations VALUES
            (1,0,0,'synonyms','y',''),
            (1,1,0,'antonyms','y',''),
            (1,2,0,'hypernyms','q',''),
            (2,-1,0,'hypernyms','x',''),
            (3,1,0,'synonyms','x',''),
            (2,0,1,'synonyms','x','other'),
            (4,1,1,'alt_of','y',''),
            (1,2,2,'instances','missing',''),
            (2,0,0,'coordinate_terms','y','');
        """)
        keys = {("x", "y"), ("x", "q"), ("y", "w"), ("x", "missing")}
        keys.update({(y, x) for x, y in keys})
        collect(db, keys, folder)
        literal(
            [
                Link("x", "y", "near", 1, 22, 3, 4, 5, "near"),
                Link("x", "Q", "synonyms", 1, 23, 4, 5, 6, "syn"),
            ],
            keys,
            folder,
        )
        evidence = inventory(folder)
        strict = evidence["local"]
        broad = evidence["broad"]
        self.assertEqual(
            strict.flags(("x", "y")),
            {
                "both_heads",
                "any_main",
                "any_link",
                "direct",
                "synonym",
                "antonym",
                "conflict",
            },
        )
        self.assertIn("inverse", strict.flags(("y", "x")))
        self.assertIn("broader", strict.flags(("x", "q")))
        self.assertIn("one_head", strict.flags(("x", "q")))
        self.assertIn("narrower", strict.flags(("q", "x")))
        self.assertIn("both_heads", broad.flags(("x", "q")))
        self.assertIn("inverse", broad.flags(("x", "q")))
        self.assertIn("narrower", broad.flags(("x", "y")))
        self.assertIn("alternative", broad.flags(("y", "w")))
        self.assertEqual(strict.flags(("y", "w")), {"one_head"})
        self.assertEqual(strict.flags(("x", "missing")), {"one_head", "any_link"})
        self.assertIn("near", evidence["literal"].flags(("y", "x")))
        self.assertEqual(evidence["literal"].flags(("x", "q")), {"one_head"})

    def test_assignment(self) -> None:
        """One two-link trial can add two lexical links but only one win."""
        c = Matched()
        for a, b in [(2, 0), (1, 1), (0, 1)]:
            c.add(a, b)
        self.assertEqual((c.original, c.switched), (3, 2))
        self.assertEqual((c.wins, c.ties, c.losses), (1, 1, 1))
