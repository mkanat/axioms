"""Check row identity, revision selection and the two Wikipedia preparations."""

# ruff: file-ignore[pytest-unittest-assertion]  # Run with the standard library.

from __future__ import annotations

import tempfile
import unittest
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from ai.training.corpus import abstracts, encyclopedia


class Sources(unittest.TestCase):
    """Use artificial pages. Never read a prepared corpus or download a shard."""

    def test_tokens(self) -> None:
        """Keep parentheses and dates as positions, normalize apostrophes."""
        self.assertEqual(
            encyclopedia.tokenize("L\u2019alpha-beta (1999)\nabc\tdef?"),
            "L'alpha-beta ( 1999 ) abc def ?",
        )

    def test_split(self) -> None:
        """An earlier duplicate wins regardless of the split of the later page."""
        p, q = (
            next(str(i) for i in range(1000) if encyclopedia.split(str(i)) == split)
            for split in ("test", "train")
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            a, b = folder / "a", folder / "b"
            a.write_text(f"{p}\tKeep\tA page\n", encoding="utf-8")
            b.write_text(f"{q}\tLose\ta PAGE\n", encoding="utf-8")
            encyclopedia.prepare([a, b], folder)
            for ext, body in [("ids", p), ("titles", "Keep"), ("txt", "A page")]:
                self.assertEqual(
                    (folder / f"test.{ext}").read_text(encoding="utf-8"), body + "\n"
                )
                self.assertEqual((folder / f"train.{ext}").stat().st_size, 0)

    @unittest.skipUnless(find_spec("duckdb"), "Requires optional Parquet reader")
    def test_revisions(self) -> None:
        """Replace a superseded title, keep the first tied revision, omit nulls."""
        db = import_module("duckdb")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "parts").mkdir()
            paths = [folder / "a.parquet", folder / "b.parquet"]
            with db.connect() as session:
                session.execute(
                    """COPY (SELECT * FROM (VALUES
                    ('1','Old','first',1), ('2','Tie','kept',5)
                    ) p(id,title,text,revision)) TO $1 (FORMAT PARQUET)""",
                    [str(paths[0])],
                )
                session.execute(
                    """COPY (SELECT * FROM (VALUES
                    ('1','New','line\ntwo',3), ('2','Tie','drop',5), ('3','Empty',NULL,5)
                    ) p(id,title,text,revision)) TO $1 (FORMAT PARQUET)""",
                    [str(paths[1])],
                )
            skip = abstracts.duplicates(paths)
            self.assertEqual(skip, {str(paths[0]): {0}, str(paths[1]): {1}})
            with patch.object(abstracts, "DEST", folder):
                results = [
                    abstracts.extract((path, skip[str(path)])).read_text(
                        encoding="utf-8"
                    )
                    for path in paths
                ]
            self.assertEqual(results, ["2\tTie\tkept\n", "1\tNew\tline two\n"])
