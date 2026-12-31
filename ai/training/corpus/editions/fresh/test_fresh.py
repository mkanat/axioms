# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the address screens and the two extraction paths on synthetic text."""

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from ai.training.corpus.editions import archive, usfm
from ai.training.corpus.editions.fresh import audit, divisions, lookup, prepare, source
from ai.training.corpus.editions.lookup import Ref


class Exports(unittest.TestCase):
    """Check that reformatting and verse omissions cannot silently pass."""

    def test_markers(self) -> None:
        """Compare the one-line reader and the full parser before tokenization."""
        raw = (
            "\\id EST\n\\h Title\n\\c 1\n\\p\n"
            "\\v 1 A \\add small\\add* bird.\n\\v 2 Two!\n"
            "\\c 2\n\\p\n\\v 1 Another day.\n"
        )
        marked = list(audit.marked("EST", raw))
        self.assertEqual(marked[0], (Ref("EST", 1, 1), 5, "A [small] bird."))
        self.assertEqual(marked[-1], (Ref("EST", 2, 1), 9, "Another day."))
        table = {v.ref: v for v in usfm.parse("EST", raw)}
        plain = {r: usfm.normalize(text) for r, _, text in marked}
        source.compare(table, plain)
        empty: dict[Ref, str] = {}
        for bad in (
            dict(reversed(list(plain.items()))),
            empty,
            {**plain, marked[0][0]: "A small bird !"},
        ):
            with self.assertRaises(ValueError):
                source.compare(table, bad)
        table[marked[0][0]].lacuna = True
        with self.assertRaises(ValueError):
            source.compare(table, plain)

    def test_bad_markers(self) -> None:
        """Require one physical verse line and contiguous numbering in the audit."""
        for tail in (
            "",
            r"\c 1",
            "\\c 1\n\\v 1 no paragraph",
            "\\v 1 no chapter",
            "\\c 1\n\\p\n\\v 2 gap",
            "\\c 1\n\\p\n\\v 1 bad \\tag",
            "\\c 1\n\\p\n\\v 1 fine\nextra text",
        ):
            with self.subTest(tail=tail), self.assertRaises(ValueError):
                list(audit.marked("EST", "\\id EST\n" + tail))

    def test_archives(self) -> None:
        """Fail on a changed cached member even in a correctly named archive."""
        with TemporaryDirectory() as name:
            root = Path(name)
            (root / "raw").mkdir()
            key = source.SOURCES["one"]
            path = root / "raw" / f"{key}_vpl.zip"
            with ZipFile(path, "w") as z:
                z.writestr(f"{key}_vpl.txt", "EST 1:1 Altered\n")
            with self.assertRaisesRegex(ValueError, "Changed input"):
                source.fetch(key, "vpl", root)
            with self.assertRaisesRegex(ValueError, "Unknown"):
                source.fetch("other", "vpl", root)
            member = archive.combined(path, key, "vpl")
            with (
                patch.object(source, "checksums", return_value={path.name: member}),
                redirect_stdout(StringIO()) as output,
            ):
                self.assertEqual(source.fetch(key, "vpl", root), path)
            self.assertIn("repackaged", output.getvalue())


class Divisions(unittest.TestCase):
    """Exercise shifts with and without changes in chapter size."""

    def test_chapter(self) -> None:
        """Notice even a same-size change of numbers and spare adjacent books."""
        prior = {Ref("EST", c, v) for c in range(1, 4) for v in range(1, 5)}
        prior.update({Ref("JOL", 1, 1), Ref("JOL", 1, 2)})
        missing = Ref("EST", 2, 2)
        extra = Ref("EST", 2, 5)
        other = (prior - {missing}) | {extra}
        why = divisions.inventory(prior, {"one": prior, "two": other})
        self.assertEqual(why[missing], {"chapter", "missing-two"})
        self.assertEqual(why[extra], {"extra"})
        self.assertEqual(why[Ref("EST", 2, 4)], {"chapter"})
        self.assertEqual(why[Ref("EST", 1, 4)], {"adjacent"})
        self.assertEqual(why[Ref("EST", 3, 1)], {"adjacent"})
        self.assertEqual(why[Ref("EST", 3, 4)], {"final"})
        self.assertNotIn(Ref("EST", 1, 3), why)
        self.assertNotIn(Ref("JOL", 1, 1), why)
        audit.boundaries(prior, {("EST", 2)}, why)
        del why[Ref("EST", 1, 4)]
        with self.assertRaisesRegex(ValueError, "adjacent"):
            audit.boundaries(prior, {("EST", 2)}, why)

    def test_shared_words(self) -> None:
        """Count case-folded runs once, even when a repetition is in the same verse."""
        words = divisions.unique([(1, ["A", "duck", "duck"]), (3, ["a", "Blue-bird"])])
        self.assertEqual(words, {"blue": 3, "bird": 3})

    def test_partial_shift(self) -> None:
        """Detect a shifted fragment even when most words stayed in place."""
        main: dict[str, int] = dict.fromkeys("abcde", 1)
        other = {"a": 2, "b": 2, "c": 1, "d": 1, "e": 1}
        self.assertEqual(list(divisions.offsets(main, [other])), [(1, 2, 2, 3)])
        self.assertFalse(list(divisions.offsets(main, [{"a": 2}, {"a": 2}])))

    def test_consecutive(self) -> None:
        """Require two successive displacements to the same side for distant votes."""
        main = {"a": 2, "b": 3, "c": 4}
        other = {"a": 5, "b": 6, "c": 8}
        self.assertEqual(
            list(divisions.offsets(main, [other, other])),
            [(2, 5, 2, 0), (3, 6, 2, 0)],
        )
        self.assertFalse(list(divisions.offsets(main, [other])))
        self.assertFalse(list(divisions.offsets(main, [other, other, main, main])))


class Projection(unittest.TestCase):
    """Check the split files without fetching any source or using historical data."""

    def test_subset(self) -> None:
        """Preserve gaps, source locations and the original index through rejection."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            prior = root / "prior"
            prior.mkdir()
            (prior / "dev.ids").write_text(
                "".join(f"EST\t1\t{v}\n" for v in (1, 2, 3, 5, 6)), encoding="utf-8"
            )
            (prior / "dev.excluded.tsv").write_text(
                "EST\t1\t4\tmissing\n", encoding="utf-8"
            )
            for key in divisions.WITNESSES:
                (prior / f"dev.{key}.txt").write_text(
                    "Run .\nAcross .\nThat hill .\nStop .\nEnd .\n", encoding="utf-8"
                )
            hashes = {p.name: source.digest(p) for p in prior.iterdir()}
            tables: dict[str, source.Verses] = {}
            exports: dict[str, audit.Export] = {}
            for key in lookup.EDITIONS:
                middle = "That hill" if key == "one" else "Across"
                raw = (
                    "\\id EST\n\\c 1\n\\p\n\\v 1 Run.\n"
                    f"\\v 2 {middle}.\n\\v 3 An owl.\n"
                    "\\v 4 Far.\n\\v 5 Stop.\n\\v 6 End.\n"
                )
                tables[key] = {v.ref: v for v in usfm.parse("EST", raw)}
                exports[key] = {
                    r: (n, usfm.normalize(t)) for r, n, t in audit.marked("EST", raw)
                }
            with (
                patch.object(archive, "table", return_value=hashes),
                redirect_stdout(StringIO()),
            ):
                prepare.write("dev", prior, tables, root)
                old, _ = prepare.original("dev", prior)
                kept = audit.check_rows("dev", old, exports, root)
            self.assertEqual(kept, {Ref("EST", 1, 1), Ref("EST", 1, 5)})
            self.assertEqual(
                (root / "dev.original.tsv").read_text(encoding="utf-8"), "0\n3\n"
            )
            self.assertEqual(audit.exclusions("dev", root)[Ref("EST", 1, 3)], {"shift"})
            self.assertEqual(
                audit.replay("dev", prior, exports, set()),
                {"EST\t1\t2\tone\t3\t8\t0"},
            )
            row = list(lookup.rows("dev", ["two"], root))[-1]
            self.assertEqual((row.row, row.text), (1, {"two": ("Stop", ".")}))
            (root / "dev.original.tsv").write_text("0\n1\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Wrong original row"):
                audit.check_rows("dev", old, exports, root)
            (root / "dev.drift.tsv").write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Drift endpoints"):
                audit.exclusions("dev", root)

    def test_invalid_rows(self) -> None:
        """Reject bad keys, truncated editions and repeated, empty or unordered rows."""
        with TemporaryDirectory() as name:
            root = Path(name)
            for books in (list[str](), ["one", "one"], ["invalid"]):
                with self.assertRaises(ValueError):
                    list(lookup.rows("dev", books, root))
            for ids, text in (
                ("EST 1 1\nEST 1 2\n", "Here\n"),
                ("EST 1 1\n", "One\nTwo\n"),
                ("JHN 1 1\n", "Wrong split\n"),
                ("EST 1 0\n", "Invalid\n"),
                ("EST 1 1\nEST 1 1\n", "Again\nAgain\n"),
                ("EST 1 2\nEST 1 1\n", "Two\nOne\n"),
                ("EST 1 1\n", "\n"),
            ):
                (root / "dev.ids").write_text(ids, encoding="utf-8")
                (root / "dev.one.txt").write_text(text, encoding="utf-8")
                with self.subTest(ids=ids), self.assertRaises(ValueError):
                    list(lookup.rows("dev", ["one"], root))
