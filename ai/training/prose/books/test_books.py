# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Independent tiny PG-like books exercise the exact transport and exposure checks."""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import build as index
from ai.training.prose.books.prepare import build
from ai.training.prose.books.report import Counts, archive, summary
from ai.training.prose.books.run import execute, work
from ai.training.prose.history.live import complete
from ai.training.prose.prepare import Stats
from ai.training.prose.run import compile_program


def corpus(root: Path, train: list[list[str]], held: list[list[str]]) -> Path:
    """Prepare a small independent index, plus one dev book which must be excluded."""
    source = root / "pg"
    (source / "parts").mkdir(parents=True)
    ledger = ["split\tid\trows\ttokens\tsha256"]
    for part, books in (("train", train), ("dev", [["omitted"], *held])):
        docs: list[str] = []
        ids: list[str] = []
        for number, rows in enumerate(books):
            name = f"{part}{number}"
            text = "\n".join(rows) + "\n"
            docs.append(text)
            ids.extend([name + "\n"] * len(rows))
            (source / "parts" / name).write_text(text, encoding="utf-8")
            digest = hashlib.sha256(text.encode()).hexdigest()
            ledger.append(f"{part}\t{name}\t{len(rows)}\t{len(text.split())}\t{digest}")
        (source / f"{part}.txt").write_text("".join(docs), encoding="utf-8")
        (source / f"{part}.ids").write_text("".join(ids), encoding="ascii")
    (source / "books.tsv").write_text("\n".join(ledger) + "\n", encoding="ascii")
    with redirect_stdout(io.StringIO()):
        index(source / "train.txt", source / "index")
    return source


def fields(file: Path) -> list[int]:
    """Read a little-endian integer table."""
    return list(array("I", file.read_bytes()))


class Maps(unittest.TestCase):
    """Boundaries, omitted books, unknown Masses and train identity."""

    def test_maps(self) -> None:
        """Exclude complete books and reset ordinals independently in each split."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            src = corpus(
                root, [["ThE fox", "."], ["Dog"]], [["The hen", "."], ["HEN !"]]
            )
            self.assertEqual(build(src, root, "train", set()), Stats(2, 3, 4))
            self.assertEqual(build(src, root, "dev", {"dev0"}), Stats(2, 3, 5))
            held = root / "prose" / "dev"
            self.assertEqual(fields(held / "pages"), [0, 0, 1])
            self.assertEqual(fields(held / "starts"), [2, 5, 7, 10])
            self.assertEqual(fields(held / "text"), [0, 0, 1, 5, 0, 3, 0, 5, 6, 0])
            self.assertEqual((held / "new").read_text(encoding="utf-8"), "hen\n!\n")
            self.assertEqual(
                (held / "letters").read_bytes(), bytes((0, 1, 1, 0, 1, 1, 0))
            )
            self.assertEqual((root / "links" / "index").resolve(), src / "index")
            (src / "parts" / "dev1").write_bytes(b"wrong\n")
            with self.assertRaisesRegex(ValueError, "revision"):
                build(src, root, "dev", {"dev0"})
            (src / "train.ids").write_bytes(b"wrong\n")
            with self.assertRaisesRegex(ValueError, "training book ID"):
                build(src, root, "train", set())

    def test_duplicate(self) -> None:
        """Even a duplicate in an omitted book should invalidate the inventory."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            src = corpus(root, [["omitted"]], [["Fox"]])
            with self.assertRaisesRegex(ValueError, "Repeated book"):
                build(src, root, "dev", {"dev0"})


class Local(unittest.TestCase):
    """Compare all local decisions against the original article implementation."""

    memory: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once for the synthetic local-history checks."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.memory = compile_program("books/memory", Path(temp.name))

    def run_local(self, held: list[list[str]]) -> Path:
        """Run the streaming writer and the exact replay on every cut."""
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        src = corpus(root, [["a b c e f ."]], held)
        build(src, root, "dev", {"dev0"})
        subprocess.run([self.memory, root, "dev", root, "1"], check=True)
        return root

    def test_incremental(self) -> None:
        """Force large and small votes, partial matches and ties that later break."""
        words = ["a b c d", "b c e f .", "b c .", "c", "a c e", "d c b", "b e f", "a c"]
        repeated = [words[(i * 5) % len(words)] for i in range(600)]
        root = self.run_local(
            [[*repeated, " ".join(repeated[:220]) + " novel c"], ["a b c"]]
        )
        # The first cut of the new book has no access to the others.
        for source in "epjs":
            records = fields(root / f"dev.{source}")
            self.assertEqual(records[-24:-16], [0] * 8)
        self.assertTrue(any(n > 64 for n in fields(root / "dev.p")[1::8]))

    def test_future(self) -> None:
        """No new actual continuation can alter any decision at this opening."""
        prefix = "s x b c a b e f c x b c"
        rows = ["x b c a b a", "x b c e b a", "y b c e b a"]
        a = self.run_local([[*rows, prefix]])
        b = self.run_local([[*rows, prefix + " and later text", "s x b c different"]])
        for source in ["e", "p", "j", "s", "recent"]:
            first = (a / f"dev.{source}").read_bytes()
            self.assertEqual(first, (b / f"dev.{source}").read_bytes()[: len(first)])
        raw = a / "prose" / "dev"
        text = fields(raw / "text")
        starts = fields(raw / "starts")
        paragraphs = [
            text[begin : stop - 1] for begin, stop in itertools.pairwise(starts)
        ]
        reply = fields(a / "dev.j")[-8:]
        for whole, field in ((True, 3), (False, 5)):
            answer = complete(paragraphs[-1], paragraphs[:-1], 0, [], whole=whole)
            self.assertEqual(answer.width, reply[0])
            self.assertEqual(answer.witnesses, reply[1])
            self.assertIsNotNone(answer.paragraph)
            self.assertIsNotNone(answer.position)
            origin = starts[answer.paragraph or 0] + (answer.position or 0)
            self.assertEqual(origin, reply[field])


class Transport(unittest.TestCase):
    """Use the actual training writer, transfer writer and exposure scan together."""

    def test_end_to_end(self) -> None:
        """Include an absent six made by return, a later echo and a familiar row."""
        train: list[list[str]] = [
            ["we call decoy to the stand . next came the wind"],
            ["we call bird to the stand . next came the wind"],
            ["we call alder to the stand . next came alder into focus ."],
            ["we call tall cedar to the stand . next came tall cedar into focus ."],
            ["we call pine to the stand . next came pine into focus ."],
            ["the " * 31000],
        ]
        first = "we call silver fir to the stand . next came silver fir into focus ."
        held = [
            [
                first,
                first,
                "the " * 40,
                train[0][0],
                "garden gate marigold blows in rain .",
                "garden gate marigold blows in rain . here garden gate marigold",
            ],
            ["an unknown silver fir"],
            ["another book .", "another book ."],
        ]
        with TemporaryDirectory() as temp:
            root = Path(temp)
            src = corpus(root, train, held)
            build(src, root, "train", set())
            stats = build(src, root, "dev", {"dev0"})
            commands = (
                "index",
                "memory",
                "literal",
                "return",
                "issue",
                "screen",
                "judge",
            )
            for step in commands:
                execute(root, "dev", step, verify=True)
            output = work(root)
            public = root / "published"
            public.mkdir()
            archive(root, "dev", ["a", "b", "c"], public)
            with (public / "dev.examples.tsv").open(encoding="utf-8") as examples:
                replies = {
                    r["kind"]: r for r in csv.DictReader(examples, delimiter="\t")
                }
            hit = replies["return_hit"]
            self.assertEqual(hit["actual"], hit["after"])
            self.assertIn("silver fir", hit["after"])
            self.assertNotIn("silver fir", hit["before"])
            with (output / "dev.origins.tsv").open(encoding="ascii") as origins:
                raw = list(csv.DictReader(origins, delimiter="\t"))
            self.assertTrue(
                any(r["group"] == "support" and r["source"] == "both" for r in raw)
            )
            self.assertTrue(
                any(r["group"] == "joint_target" and r["evidence"] == "0" for r in raw)
            )
            self.assertTrue(
                any(r["group"] == "joint_target" and int(r["after"]) for r in raw)
            )
            selected = (output / "dev.selection").read_text(encoding="ascii").split()[0]
            with (output / "dev.paired.tsv").open(encoding="ascii") as file:
                data = {
                    (row["book"], row["group"], row["metric"], row["trial"]): row
                    for row in csv.DictReader(file, delimiter="\t")
                    if row["base"] == ("one" if row["trial"] == "return" else selected)
                }
            self.assertGreater(int(data[("0", "unseen", "six", "return")]["win"]), 0)
            self.assertEqual(int(data[("0", "unseen", "six", "return")]["before"]), 0)
            self.assertGreater(int(data[("0", "book_only", "six", "joint")]["win"]), 0)
            self.assertGreater(
                int(data[("0", "all", "six", "return")]["n"]),
                int(data[("0", "clear", "six", "return")]["n"]),
            )
            self.assertEqual(
                sum(int(data[(str(i), "all", "end", "return")]["n"]) for i in range(3)),
                stats.paragraphs,
            )
            self.assertEqual(
                sum(
                    int(data[(str(i), "all", "first", "return")]["n"]) for i in range(3)
                ),
                stats.tokens,
            )


class Concentration(unittest.TestCase):
    """One large book can reverse the sign of the equal-book comparison."""

    def test_reversal(self) -> None:
        """Check the largest deletion, positive contributors and paired counts."""
        counts = {
            0: Counts(1000, 0, 10, 10, 10, 0),
            1: Counts(10, 1, 0, 1, 0, 1),
            2: Counts(10, 1, 0, 1, 0, 1),
        }
        r = summary(("all", "six", "a", "b"), counts, 0)
        self.assertEqual(r["net"], 8)
        self.assertEqual(r["mean_pp"], "-6.333333")
        self.assertEqual(r["net_without_longest"], -2)
        self.assertEqual(r["n_without_top3"], 20)
        self.assertEqual(r["loo_min_pp"], "-10.000000")
        self.assertEqual(r["up"], 1)
        self.assertEqual(r["down"], 2)
