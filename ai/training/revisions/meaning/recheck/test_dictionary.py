# ruff: file-ignore[pytest-unittest-assertion]
"""Check the independent lexical comparison on synthetic, local examples."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from fractions import Fraction
from io import BytesIO
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest import TestCase

from ai.training.revisions.meaning.recheck.compare import winner
from ai.training.revisions.meaning.recheck.dictionary import (
    Counts,
    Lexicon,
    Support,
    dictionary,
    intermediaries,
    observations,
    partners,
    signed,
    strict,
)


class RecheckTest(TestCase):
    """Verify the assumptions shared by the small and large comparisons."""

    def test_dictionary(self) -> None:
        """Reject conflicting whole entries and keep exact direction and case."""
        with TemporaryDirectory() as path:
            folder = Path(path)
            with closing(sqlite3.connect(folder / "entries.sqlite")) as db:
                db.executescript("""
                    CREATE TABLE entries (id, head, source);
                    INSERT INTO entries VALUES
                       (1, 'fern', ''), (2, 'wood', ''), (3, 'wood', 'marked');
                    CREATE TABLE relations (entry, sense, target, kind, source);
                    INSERT INTO relations VALUES
                       (1, 0, 'wood', 'synonyms', ''),
                       (2, -1, 'fern', 'antonyms', ''),
                       (1, 1, 'soil', 'synonyms', ''),
                       (1, 1, 'Soil', 'antonyms', ''),
                       (1, 1, 'soil', 'antonyms', 'marked'),
                       (1, 1, 'snow', 'antonyms', ''),
                       (1, -1, 'rain', 'antonyms', ''),
                       (2, 2, 'soil', 'synonyms', ''),
                       (3, 2, 'soil', 'antonyms', '');
                """)
            (folder / "direct.tsv").write_text(
                "soil\tfern\tsynonyms\t42\t14\t1\t2\t2\tsyn\n"
                "fern\tsoil\tnear\t23\t15\t1\t2\t2\tnear\n"
                "fern\tsnow\tantonyms\t23\t15\t1\t2\t2\tant\n",
                encoding="ascii",
            )
            links = dictionary(["", "fern", "wood", "soil", "snow", "rain"], folder)
        self.assertEqual(
            links.kinds, {(1, 3): "synonyms", (1, 4): "antonyms", (2, 3): "synonyms"}
        )
        self.assertEqual(set(links.panels(1, 3, 4)), {"sense", "one_sense"})
        links.lines[(1, 3)] = {("23", "15", "2")}
        self.assertEqual(set(links.panels(1, 3, 4)), {"sense", "one_sense", "literal"})
        links.lines[(1, 3)].add(("23", "15", "1"))
        self.assertIn("one_definition", links.panels(1, 3, 4))
        links.senses[(1, 4)] = {(2, 1)}
        self.assertEqual(set(links.panels(1, 3, 4)), {"sense", "literal"})

    def test_intermediaries(self) -> None:
        """Deduplicate reversed witnesses and check unlabeled arms and their union."""
        rows = [(5, 1, 2), (5, 2, 1), (6, 2, 1), (6, 3, 2), (7, 3, 2)]
        with TemporaryDirectory() as path:
            folder = Path(path)
            (folder / "edits").write_bytes(b"".join(pack("<3I24x", *r) for r in rows))
            direct, graph = observations(Lexicon(kinds={(1, 2): "synonyms"}), folder)
        self.assertEqual(direct, {(1, 2): 2})
        self.assertEqual(intermediaries(graph, 1, 3), 0)
        graph[3][2].add(8)
        graph[2].update({i: {1, 2} for i in range(4, 66)})
        self.assertEqual(intermediaries(graph, 1, 3), 1)
        graph[2][66] = {1, 2}
        self.assertEqual(intermediaries(graph, 1, 3), 0)

    def test_direct_precedence(self) -> None:
        """A single reversed exchange blocks an otherwise eligible indirect pair."""
        names = ["", "whole word", "part", "word form", "letter", "token"]
        links = Lexicon(
            kinds={(1, 2): "synonyms", (1, 3): "antonyms", (1, 4): "synonyms"}
        )
        rows = [(2 * i + k, i, 5) for i in range(1, 5) for k in range(2)]
        rows.append((25, 2, 1))
        with TemporaryDirectory() as path:
            folder = Path(path)
            (folder / "edits").write_bytes(b"".join(pack("<3I24x", *r) for r in rows))
            (folder / "ranges").write_bytes(bytes(8 * (len(names) + 1)))
            (folder / "samples").write_bytes(b"")
            rivals = partners(names, links, folder)
        self.assertEqual(
            rivals[("pages", 1, "synonyms")], [Support(2, 1, 0, apart=True)]
        )
        self.assertEqual(
            rivals[("third", 1, "synonyms")], [Support(4, 1, 0, apart=True)]
        )
        self.assertNotIn(("third", 1, "antonyms"), rivals)

    def test_positions(self) -> None:
        """Exclude joint pages, zero slots, repetitions and matches at other offsets."""
        rows = [
            (1, 0, 4, 4, 5),
            (2, 0, 4, 6, 7),
            (3, 8, 8, 8, 8),
            (3, 8, 8, 8, 8),
            (4, 0, 4, 4, 6),
        ]
        stream = BytesIO(b"".join(pack("<5I", *row) for row in rows))
        offsets = pack("<6I", 0, 0, 0, 3, 3, 2)
        self.assertEqual(signed(stream, offsets, 1, 2), 2)

    def test_spelling(self) -> None:
        """Apply the length threshold and combine letters over boundaries."""
        self.assertFalse(strict("red", "black"))
        self.assertFalse(strict("up on", "pond"))
        self.assertTrue(strict("upon", "blue"))

    def test_ties(self) -> None:
        """Give half credit in a comparison and abstain on tied or zero leaders."""
        counts = Counts()
        counts.add(Support(2, 4, 7, apart=True), Support(3, 2, 7, apart=True))
        counts.add(Support(2, 4, 7, apart=True), Support(4, 4, 8, apart=True))
        self.assertEqual(counts.average(control=False), Fraction(3, 4))
        self.assertEqual(counts.average(control=True), Fraction(1, 4))
        rows = [(1, 2, 32, 4, 0), (1, 3, 32, 4, 7)]
        self.assertEqual(winner(rows, 3), 0)
        self.assertEqual(winner(rows, 4), 3)
        self.assertEqual(winner(rows[:1], 4), 0)
