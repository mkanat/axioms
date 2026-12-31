"""Check the post hoc removal of full name spellings from discovery rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.completion.index import build
from ai.training.phrasing.ordering.exclude import blocked
from ai.training.phrasing.ordering.positions import Origin
from ai.training.phrasing.ordering.run import Reader
from ai.training.subjects.case import write


class TestExclusion(unittest.TestCase):
    """Match exact word sequences on both sides of a pair."""

    def test_whole_sequences(self) -> None:
        """Include headings, embedded sequences and punctuation but avoid substrings."""
        with tempfile.TemporaryDirectory() as folder:
            here = Path(folder)
            source = here / "train.txt"
            titles = here / "train.titles"
            source.write_text(
                "Met iri Pond .\nIri Ponds .\nNothing .\nAlso A B . C\nIri Pond\n",
                encoding="utf-8",
            )
            titles.write_text(
                "Nothing\nIri Ponds\nA site ( Iri Pond )\nA C\nIri Pond\n",
                encoding="utf-8",
            )
            build(source, here / "index")
            write(here)
            reader = Reader(here)
            reader.pairs[Origin(1, 2, 3, 4)] = [(0, 1), (2, 3)]
            names = {"iri pond", "a b . c"}
            self.assertEqual(blocked(reader, titles, names), {0, 2, 3})
