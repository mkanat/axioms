# ruff: file-ignore[pytest-unittest-assertion]
"""Checks for paired leakage, ties, signed offsets, and title-free recovery."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.align import ledger, prepare, score
from ai.training.simple.align.ledger import METHODS, Book, Pair
from ai.training.simple.align.prepare import HIDDEN, MASS, Name


def data(root: Path, key: str, language: str, rows: list[str]) -> None:
    """Create raw, case-sensitive introductions for both cohorts."""
    (root / "different").mkdir(exist_ok=True)
    (root / f"{key}.{language}.txt").write_text(
        "".join(f"{w}\n" for w in rows), encoding="utf-8"
    )
    (root / "different" / f"{key}.{language}.txt").write_text(
        f"Additional {key} text\n", encoding="utf-8"
    )


class Align(unittest.TestCase):
    """Supply the same labels to the checker after generating the answers."""

    work: ClassVar[Path]
    data: ClassVar[Path]
    folder: ClassVar[Path]
    writer: ClassVar[Path]
    full: ClassVar[Book]
    hidden: ClassVar[Book]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Permit the calibration target to share words with a training alternative."""
        temp = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.data = temp
        cls.work = temp / "work"
        data(
            temp,
            "train",
            "en",
            [
                "Name A of B x y z",
                "Unknown L M N sun rain snow",
                "TITLED 100",
                "Capital",
                "Tie",
                "Tie",
                *(["common"] * 65),
            ],
        )
        data(
            temp,
            "train",
            "simple",
            [
                "Name A of B x y z",
                "Another P Q R sun rain snow",
                "TITLED 100",
                "Capital",
                "Tie",
                "",
                *(["common"] * 65),
            ],
        )
        data(
            temp,
            "dev",
            "en",
            [
                "Changed S T U amber silver gold",
                "Only! 91",
                "Third page now is moss like clay",
                "No",
                "Zero",
            ],
        )
        data(
            temp,
            "dev",
            "simple",
            [
                "Here J K L gold silver amber",
                "Only! 91",
                "Last two names were moss like clay",
                "Zero",
                "",
            ],
        )
        cls.folder = prepare.prepare("dev", temp, cls.work)
        cls.writer = prepare.compile_program("match", cls.work)
        prepare.write(cls.folder, cls.writer)
        ledger.export("dev", cls.work)
        score.run("dev", temp, cls.work)
        cls.full = Book(cls.folder, "visible")
        cls.hidden = Book(cls.folder, "hidden")

    @staticmethod
    def choice(book: Book, q: Name, method: str = "places") -> Pair:
        """Read the winner for a Simple query."""
        i = book.names["simple"].index(q)
        return book.nomination(i, "simple", METHODS.index(method))

    def test_external_labels(self) -> None:
        """The pair ids stay out of the writer."""
        self.assertEqual(
            {f.name for f in (self.folder / "public").iterdir()}, {"en", "simple"}
        )
        self.assertNotEqual(self.full.names["en"], self.full.names["simple"])
        self.assertEqual(
            self.choice(self.full, Name("dev", "same", 3)).target,
            Name("dev", "same", 4),
        )
        self.assertEqual(self.choice(self.full, Name("dev", "same", 4)).ties, 0)
        self.assertEqual(self.choice(self.full, Name("train", "same", 4)).ties, 2)

    def test_both_ways(self) -> None:
        """Two common rare singletons give strong confirmation in both directions."""
        name = Name("dev", "same", 2)
        self.assertEqual(self.choice(self.hidden, name), Pair(name, 1, 1, 1))
        self.assertEqual(self.choice(self.full, Name("train", "same", 3)).strict, 0)
        self.assertEqual(self.choice(self.full, Name("train", "same", 6)).ties, 0)

    def test_positions(self) -> None:
        """The two most distinctive words have opposite order."""
        q = Name("dev", "same", 0)
        i = self.hidden.names["simple"].index(q)
        values = self.hidden.votes["simple"]
        forward = ledger.request(values, i, METHODS.index("same_order"))
        backward = ledger.request(values, i, METHODS.index("opposite"))
        self.assertEqual(forward.rank >> 24, 1)
        self.assertEqual(backward.rank >> 24, 3)

    def test_hidden(self) -> None:
        """A repeated lowercase spelling of an opening is excluded anywhere later."""
        ids: dict[str, int] = {}
        seq = prepare.row("At a place . at amber A 110 ö ä . x".encode(), ids)
        self.assertEqual(seq[0], 12)
        self.assertEqual(
            [w & (MASS - 1) for w in seq[1:] if w & HIDDEN],
            [ids[w] for w in ("amber", "ö", "ä", "x")],
        )
        self.assertEqual(self.choice(self.hidden, Name("dev", "same", 1)).ties, 0)
        self.assertEqual(
            self.choice(self.full, Name("dev", "same", 1), "numbers").ties, 1
        )

    def test_equal_evidence(self) -> None:
        """Changing the blind order preserves unique nominations."""
        root = self.work / "changed"
        stage = prepare.prepare("dev", self.data, root, seed=333)
        prepare.write(stage, self.writer)
        second = Book(stage, "visible")
        for name in self.full.names["simple"]:
            first = self.choice(self.full, name)
            other = self.choice(second, name)
            self.assertEqual(first.ties, other.ties)
            if first.ties <= 1:
                self.assertEqual(first, other)

    def test_scored(self) -> None:
        """A blank opening and an incorrect answer are still in the denominator."""
        with (self.folder / "report.tsv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))

        def find(projection: str) -> list[int]:
            answer = next(
                r
                for r in rows
                if r["projection"] == projection
                and r["cohort"] == "same"
                and r["method"] == "places"
                and r["from"] == "simple"
                and r["group"] == "all"
            )
            return [int(answer[k]) for k in ("n", "admitted", "correct")]

        self.assertEqual(find("visible"), [5, 3, 3])
        self.assertEqual(find("hidden"), [5, 2, 2])

    def test_repeated_intro(self) -> None:
        """Either side appearing in either training file counts as exposure."""
        with TemporaryDirectory() as temp:
            t = Path(temp)
            for s in ("en", "simple"):
                data(t, "train", s, [s])
                data(t, "dev", s, ["simple" if s == "en" else "else"])
            groups = score.inputs("dev", t)
            self.assertIn("training", groups[Name("dev", "same", 0)])
