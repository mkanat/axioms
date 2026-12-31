# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Run the writing and checking stages on new, invented paired observations."""

from __future__ import annotations

import csv
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override
from unittest.mock import patch

from ai.training.descriptions.expand import (
    cards,
    draft,
    effects,
    inputs,
    judge,
    ledger,
    longer,
    project,
    run,
    seat,
    statements,
    withheld,
)
from ai.training.descriptions.expand.replay.test_replay import invented_index
from ai.training.descriptions.write.encode import encode


class TestEvidence(unittest.TestCase):
    """Keep hidden text, Name and End decisions separate."""

    def test_blank(self) -> None:
        """Project every label, even with the long file entirely unavailable."""
        with TemporaryDirectory() as name:
            root = Path(name)
            base = root / "descriptions"
            base.mkdir()
            (base / "dev.clean.txt").write_text(
                "red Boat\n\nblue boat\nnew coin\nold coin\n", encoding="utf-8"
            )
            entries = project.visible(base, "dev", 0)
            self.assertEqual([e.key for e in entries], ["0", "2", "3", "4"])
            self.assertEqual(entries[0].description, ("red", "boat"))
            self.assertTrue(all(not e.opening for e in entries))
            folder = root / "output"
            with patch.object(inputs, "BASE", base):
                index = inputs.index(pilot=True)
            (index / "source").mkdir(parents=True)
            (index / "source" / "counts").write_bytes(bytes(8))
            (index / "words").write_text("\n", encoding="utf-8")
            inputs.save(index / "words", entries, folder, swap=True)
            blank = ledger.RESULT.pack(*(ledger.MISSING,) * 19)
            answers = b"".join(
                ledger.OBS.pack(i, 0, 0, 0, 0) + blank * len(ledger.METHODS)
                for i in range(4)
            )
            for study in ("primary", "swap"):
                (folder / f"{study}.ledger").write_bytes(answers)
            (base / "dev.first.txt").write_text(
                "long paragraph\nno label\n\nanother\nlast\n", encoding="utf-8"
            )
            (root / "links").mkdir()
            (root / "links" / "dev.pages").write_text(
                "0\t1\t2\t3\t4\t5\tname\n" * 5, encoding="utf-8"
            )
            with patch.object(inputs, "BASE", base), patch.object(judge, "BASE", base):
                seen = list(project.rows("dev", 0, folder, pilot=True))
                self.assertEqual([s.paired for s in seen], [False, False, True, True])
                self.assertIsNone(seen[1].article)
                effects.assess("dev", 0, folder, pilot=True)
                with (folder / "effects.tsv").open(encoding="ascii") as f:
                    totals = {
                        r["group"]: int(r["n"])
                        for r in csv.DictReader(f, delimiter="\t")
                    }
                self.assertEqual((totals["all"], totals["swapped"]), (3, 2))
                keys = folder / "keys"
                keys.write_text("0 1\n3 0\n4 -1\n", encoding="ascii")
                with self.assertRaisesRegex(ValueError, "omitted"):
                    list(project.rows("dev", 0, folder, pilot=True))

    def test_prompt(self) -> None:
        """Changing the withheld part must leave all prompt bytes unchanged."""
        with TemporaryDirectory() as name:
            root = Path(name)
            (root / "words").write_text("\nword\nhere\n", encoding="utf-8")
            (root / "dev.clean.txt").write_text(
                "word now\nword Then\nmissing\n\n", encoding="utf-8"
            )
            body = root / "dev.first.txt"
            for tag, end in (("a", "unknown"), ("b", "")):
                body.write_text(
                    f"Here it {end}\nHere she\nhere\nextra\n", encoding="utf-8"
                )
                entries = inputs.articles(root, "dev", 2)
                self.assertEqual([e.key for e in entries], ["0", "1"])
                inputs.save(root / "words", entries, root / tag, swap=True)
            for key in ("input", "keys", "swap", "unknown"):
                self.assertEqual(
                    (root / "a" / key).read_bytes(), (root / "b" / key).read_bytes()
                )
            self.assertNotIn("unknown", cards.vocabulary(root, root / "a"))
            i, j = cards.requests(root / "a" / "input")
            cross = next(cards.requests(root / "a" / "swap"))
            self.assertEqual(cross.prefix, i.prefix)
            self.assertEqual(cross.description, j.description)

    def test_anchored(self) -> None:
        """At least one fixed position and a real changed interval are required."""
        descriptions = [
            "cat",
            "dog",
            "big cat",
            "big cat",
            "big dog",
            "cold tea",
            "cold tea",
        ]
        rows = [
            inputs.Request(str(i), tuple(q.split()), ())
            for i, q in enumerate(descriptions)
        ]
        self.assertEqual(inputs.competing(rows), {3: 4, 4: 3})

    def test_metrics(self) -> None:
        """Through, prefix accuracy and an explicit stop can disagree."""
        short = cards.Answer("a", 2, "end", ("this", "one", "."))
        full = ("this", "one", ".", "that", "one", ".")
        self.assertTrue(judge.check(short, full).segment)
        self.assertFalse(judge.check(short, full).through)
        self.assertTrue(judge.check(short, full[:3]).complete)
        self.assertFalse(judge.check(short._replace(status="limit"), full[:3]).complete)
        self.assertTrue(
            judge.check(short._replace(status="limit", tokens=full), full).through
        )
        self.assertFalse(
            judge.check(short._replace(status="pass", tokens=()), ()).first
        )
        self.assertTrue(judge.check(short._replace(tokens=()), ()).first)
        self.assertEqual(statements.placement(("this",), full), 0)
        self.assertEqual(statements.placement(("one",), full), 1)
        self.assertTrue(longer.repeats(("a",) * 7))
        self.assertFalse(longer.repeats(("a",) * 6))

    def test_letters(self) -> None:
        """Each distinct head votes at most once for each connector."""
        before, variant = seat.Span((1, 2), 4), seat.Span((1, 3), 4)
        table = seat.Family()
        for _ in range(30):
            table.add(6, "old", before)
        table.add(7, "open", variant)
        self.assertEqual(table.choose(9, "olive", before)[0]["start"], before)
        table.add(8, "odd", variant)
        choices, length, known = table.choose(9, "olive", before)
        self.assertEqual((length, known), (1, 0))
        self.assertEqual(choices["start"], variant)
        self.assertEqual(choices["word"], before)
        self.assertEqual(table.choose(6, "old", before)[0]["both"], before)

    def test_assignments(self) -> None:
        """The initial holdout is just the first group in the larger check."""
        vocabulary = [str(i) for i in range(500)]
        self.assertEqual({withheld.fold(w) for w in vocabulary}, set(range(5)))
        for word in vocabulary:
            self.assertEqual(withheld.fold(word) == 0, seat.hidden(word))


class TestPrograms(unittest.TestCase):
    """Exercise the exact-boundary builder and every long-writing condition."""

    root: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Create an isolated directory for all artifacts."""
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))

    def test_seams(self) -> None:
        """Removing a spelling also removes votes for its possible boundaries."""
        folder = self.root / "parts"
        folder.mkdir()
        encode(
            folder,
            [
                ("a is a red boat .", "red boat"),
                ("b is a blue boat .", "blue boat"),
                ("c is an open gate .", "open gate"),
                ("d is an old gate .", "old gate"),
                ("e is a blue boat in town .", "blue boat"),
            ],
        )
        vocab = (folder / "words").read_text(encoding="utf-8").splitlines()
        binary = run.build("seams", folder)
        held = folder / "filter"
        for skip in (False, True):
            held.write_bytes(bytes(skip and w == "open" for w in vocab))
            subprocess.run(
                [binary, folder, folder / "closed", folder / "broad", held], check=True
            )
            closed = list(seat.read(folder / "closed"))
            self.assertEqual([c.page for c in closed], [0, 1] if skip else [0, 1, 2, 3])
            self.assertEqual(len(list(seat.read(folder / "broad"))), len(closed) + 1)
            self.assertEqual(tuple(vocab[i] for i in closed[0].seat.left), ("is", "a"))

    def test_drafts(self) -> None:
        """Caching, long replies and movement must preserve their first six."""
        folder = self.root / "movement"
        folder.mkdir()
        d: list[inputs.Ids] = [(1, 2, 3), (1, 5, 3), (1, 6, 6, 3)] * 2
        p: list[inputs.Ids] = [
            (4, 8, *r[1:-1], 7, 7, *r[1:-1], 10, *((9, 8) * 22)) for r in d
        ]
        invented_index(folder / "short", d, 10)
        invented_index(folder / "source", p, 10)
        q = folder / "questions"
        lines = [
            "0 4 3 1 91 92 3 4 8 91",
            "1 3 2 1 2 3 4 8",
            "2 3 2 1 2 3 9 9",
            "3 3 2 1 2 3 12 13",
            "4 3 2 1 2 3 12 7",
            "5 3 2 1 2 3 4 13",
            "6 3 0 1 2 3",
            "7 3 0 1 2 3",
        ]
        q.write_text("\n".join(lines) + "\n", encoding="ascii")
        writer = run.build("write", folder)
        basic = folder / "basic"
        optimized = folder / "reuse"
        subprocess.run([writer, folder, q, basic, "kept"], check=True)
        subprocess.run([writer, folder, q, optimized, "kept", "0"], check=True)
        self.assertEqual(basic.read_bytes(), optimized.read_bytes())
        text = folder / "drafts"
        subprocess.run([run.build("generate", folder), folder, q, text], check=True)
        traces = draft.read(text)
        index = longer.Rebuild(folder)
        for question, prior in zip(cards.requests(q), ledger.read(basic), strict=True):
            for method in draft.METHODS:
                for reopen in (False, True):
                    item = next(traces)
                    self.assertEqual((item.method, item.reopen), (method, reopen))
                    index.check(item, question, prior)
                    if not question.number and method == "reciprocal":
                        self.assertEqual(item.words[:6], (92, 7, 7, 91, 92, 10))
        self.assertIsNone(next(traces, None))


if __name__ == "__main__":
    unittest.main()
