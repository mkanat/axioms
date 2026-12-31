# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Use small fixtures to test alignment and comparison without downloading any text."""

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ai.training.completion.index import build
from ai.training.corpus.editions import (
    archive,
    audit,
    books,
    overlap,
    plain,
    prepare,
    usfm,
)
from ai.training.corpus.editions.lookup import BOOKS, DEV, TEST, Ref, partition, rows


class Formats(unittest.TestCase):
    """Check marker handling and explicit gaps in the numbered sources."""

    def test_markup(self) -> None:
        """Preserve nested display words but strip headings, notes and attributes."""
        text = r"""\id GEN title
\h Heading
\c 1
\s1 Chapter title
\r (Reference)
\p
\v 1 \wj “\+w Who|strong="H1234"\+w*\wj* said,\x + \xo 1.1 \xt elsewhere\x*
\q1 “[\add Well\add*] \w done|strong="G1234"\w*.”\f + \fr 1:1 \ft Note.\f*
\v 2 \bd They\bd* agree.
\p
\v 4 A test-case.
"""
        a, b, c = list(usfm.parse("GEN", text))
        self.assertEqual(a.line, 7)
        self.assertEqual(a.ref, Ref("GEN", 1, 1))
        self.assertEqual(
            a.tokens, ["“", "Who", "said", ",", "“", "Well", "done", ".", "”"]
        )
        self.assertEqual(a.breaks, [(0, 6, "p"), (4, 8, "q1")])
        self.assertEqual(b.tokens, ["They", "agree", "."])
        self.assertEqual(b.breaks, [])
        self.assertEqual(c.tokens, ["A", "test-case", "."])
        self.assertEqual(c.breaks, [(0, 10, "p")])
        self.assertTrue(b.ref.follows(a.ref))
        self.assertFalse(c.ref.follows(b.ref))

    def test_reject(self) -> None:
        """An unknown range, repeated number or unhandled marker cannot pass silently."""
        for tail in (
            r"\v 1 again",
            r"\v 2-3 range",
            r"\v 1b later",
            r"\c 3",
            r"\v 2 \bad y",
            r"\xx laid",
        ):
            with self.subTest(tail=tail), self.assertRaises(ValueError):
                list(usfm.parse("GEN", "\\id GEN\n\\c 1\n\\v 1 yes\n" + tail))

    def test_plain(self) -> None:
        """Require exact punctuation and word divisions in the second export."""
        k = Ref("JHN", 1, 1)
        bank = plain.parse("JOH 1:1 All [is] still.")
        us = {k: usfm.Verse(k, 1, ["All", "is", "still", "."])}
        self.assertFalse(prepare.compare("asv", us, bank))
        with self.assertRaises(ValueError):
            prepare.compare("asv", us, {k: "All is still !"})
        with self.assertRaises(ValueError):
            plain.parse("JOH 1:1 A\nJHN 1:1 B")

    def test_zip(self) -> None:
        """Allow repackaging and check that every used member contributes to the pin."""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "small.zip"
            digests = []
            for content, aux in (("this", "x"), ("this", "y"), ("that", "y")):
                with ZipFile(path, "w") as z:
                    z.writestr("demo_vpl.txt", content)
                    z.writestr("note", aux)
                digests.append(archive.combined(path, "demo", "vpl"))
            self.assertEqual(digests[0], digests[1])
            self.assertNotEqual(digests[0], digests[2])


class Alignment(unittest.TestCase):
    """Keep addresses together across source and output."""

    def test_groups(self) -> None:
        """Test the actual whole-book partition."""
        self.assertEqual(len(set(BOOKS)), 66)
        self.assertFalse(DEV & TEST)
        self.assertLess(DEV | TEST, set(BOOKS))
        self.assertEqual({partition(b) for b in ("JHN", "1JN", "2JN", "3JN")}, {"test"})
        self.assertEqual(
            {partition(b) for b in ("MAT", "MRK", "LUK", "ACT")}, {"train"}
        )
        self.assertFalse(Ref("ACT", 2, 1).follows(Ref("ACT", 1, 1)))

    def test_gaps(self) -> None:
        """The two versions can omit different addresses without shifting later rows."""
        keys = [Ref("GEN", 1, i) for i in range(1, 11)]
        a = {k: usfm.Verse(k, 1, ["one"]) for k in keys}
        b = {k: usfm.Verse(k, 1, ["two"]) for k in keys}
        del a[keys[1]]
        b[keys[4]].tokens = ["."]
        b[keys[7]].lacuna = True
        why = prepare.problems({"a": a, "b": b}, {"a": set(), "b": {keys[8]}})
        self.assertEqual([k.verse for k in keys if k not in why], [7, 10])
        self.assertEqual(why[keys[2]], {"adjacent"})

    def test_silent_shift(self) -> None:
        """Require two consecutive strong displacements and ignore repeated clues."""
        a = {"one": [2], "two": [3], "more": [3, 3]}
        b = {"one": [3], "two": [4], "more": [3]}
        self.assertEqual(list(audit.offsets(a, [b, b])), [(2, 1)])
        self.assertFalse(list(audit.offsets(a, [b])))
        self.assertFalse(list(audit.offsets(a, [b, b, a, a])))

    def test_lookup(self) -> None:
        """Reject wrong splits and different file lengths."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            ids = root / "dev.ids"
            ids.write_text("EST\t1\t1\n", encoding="utf-8")
            (root / "dev.web.txt").write_text("Some text .\n", encoding="utf-8")
            sample = list(rows("dev", ["web"], root))
            self.assertEqual(sample[0].text["web"], ("Some", "text", "."))
            ids.write_text("EST\t1\t1\nEST\t1\t3\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                list(rows("dev", ["web"], root))
            ids.write_text("JHN\t1\t1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                list(rows("dev", ["web"], root))


class Reuse(unittest.TestCase):
    """Check earlier matches against the complete target projections."""

    def test_run(self) -> None:
        """Do not count seven words in a long row. Do count a short full row."""
        t = overlap.Verse(
            1,
            "asv",
            overlap.letters(
                [
                    "One",
                    "!",
                    "two",
                    "three",
                    "four",
                    "five",
                    "six",
                    "seven",
                    "eight",
                    "nine",
                ]
            ),
        )
        old = overlap.Verse(0, "bbe", ("x", *t.words[:7], "z"))
        self.assertEqual(list(overlap.matches([t], [old])), [])
        found = list(overlap.matches([t._replace(words=t.words[:6])], [old]))
        self.assertEqual(found, [overlap.Match(1, "asv", 0, 6, 0, "bbe", 1)])
        other = old._replace(words=("x", *t.words, "z"))
        self.assertEqual(next(overlap.matches([t], [other])).count, 9)

    def test_literal(self) -> None:
        """The second comparison keeps punctuation and the entire hyphenated word."""
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / "source"
            data.write_text("One Two-Three , Four\n", encoding="utf-8")
            with redirect_stdout(StringIO()):
                build(data, folder / "index")
            queries = [
                overlap.Verse(0, "asv", ("one", "four")),
                overlap.Verse(1, "asv", ("one", "two-three", ",", "four")),
            ]
            hits, _, _ = books.scan(queries, folder / "index", folder, literal=True)
            self.assertEqual(hits, [None, overlap.Match(1, "asv", 0, 4, 0, "pg19", 0)])

    def test_stream(self) -> None:
        """Compare streaming with exact tuple matching for all short binary strings."""
        queries = [
            overlap.Verse(i, "web", x)
            for i, x in enumerate(
                v for n in range(12) for v in product(("x", "y"), repeat=n)
            )
        ]
        sentences = [
            "x X x x . x x x x",
            "y x X X ignored x y y y",
            "y y x y x y x x . y x y y",
            "x x x x x x x x x x x",
        ]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / "text"
            data.write_text("".join(s + "\n" for s in sentences), encoding="utf-8")
            with redirect_stdout(StringIO()):
                build(data, folder / "index")
            hits, n, words = books.scan(queries, folder / "index", folder)
        self.assertEqual(n, len(sentences))
        self.assertEqual(words, sum(len(s.split()) for s in sentences))
        source = [
            overlap.Verse(i, "pg19", overlap.letters(s.split()))
            for i, s in enumerate(sentences)
        ]
        self.assertEqual([h for h in hits if h], list(overlap.matches(queries, source)))
