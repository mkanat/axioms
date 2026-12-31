# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test exact positional writing, bounds, matched controls and reader packets."""

from __future__ import annotations

import csv
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar, override

from ai.training.editions.write.contrast import Demand, Pair, first_different, matched
from ai.training.editions.write.ledger import METHODS, Record, new_words, read_line, six
from ai.training.editions.write.reading import Item, adjudicate, packets
from ai.training.editions.write.run import END, compile_program, directions, text
from ai.training.editions.write.score import Evaluation, Exposure, distinct

GUARD = [
    f"{x} shall guard their city and keep their land .\t{x} will defend their city and keep their country ."
    for x in ("we", "they", "people")
] + ["we shall remain .\twe will remain .", "people shall stay .\tpeople will stay ."]
SOURCE = "the clans shall guard their city and keep their land ."
SHIFT = [
    "paul shall cross today .\tpaul will go across today .",
    "ren shall cross later .\tren will go across later .",
    "kate shall cross here .\tkate will go across here .",
    "sam works in the hills .\tsam works in hills .",
    "jay works in the hills .\tjay works in hills .",
    "jim works in the hills .\tjim works in hills .",
]


class Writer(unittest.TestCase):
    """Use fresh inputs with the production C++ program."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once in a private directory."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.exe = compile_program(Path(folder.name))

    def forecast(self, rows: list[str], questions: list[str]) -> list[dict[str, str]]:
        """Expose only the complete source and an incomplete target."""
        source = self.exe.with_name("pairs")
        source.write_text("\n".join(rows) + "\n", encoding="utf-8")
        result = subprocess.run(
            [self.exe, source],
            input="\n".join(questions) + "\n",
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
        return list(csv.DictReader(io.StringIO(result.stdout), delimiter="\t"))

    def test_repetition(self) -> None:
        """One inferred internal cut permits another change after an unknown actor."""
        d, e = self.forecast(GUARD, [SOURCE + "\t", SOURCE + "\tthe clans will"])
        self.assertEqual(
            d["strong"],
            "the clans will defend their city and keep their country . [End]",
        )
        self.assertEqual(d["strong_changes"], "3")
        self.assertEqual(
            d["limited"], "the clans will guard their city and keep their land . [End]"
        )
        self.assertEqual(e["strong"], "defend their city and keep their")
        self.assertEqual(e["strong_first"], "3")
        self.assertTrue(e["seed"].startswith("defend"))
        self.assertTrue(e["origin"].startswith("guard"))

    def test_offsets(self) -> None:
        """One version can require extra words or omit part of an interval."""
        a, b, c = self.forecast(
            SHIFT,
            [
                "kim shall cross later .\tkim will go",
                "kim works in the hills .\tkim works in",
                "kim works in the hills .\tkim works in hills .",
            ],
        )
        self.assertEqual(a["strong"], "across later . [End]")
        self.assertTrue(a["ledger"].startswith("1,1,2,2,3,"))
        self.assertEqual(b["strong"], "hills . [End]")
        self.assertTrue(b["ledger"].startswith("3,3,0,2,1,"))
        self.assertEqual(c["strong"], END)

    def test_tie(self) -> None:
        """Require repetition and a unique winner even in a large column."""
        x = "one old hat .\tone red hat ."
        y = "one old hat .\tone big hat ."
        opening = ["one old hat .\tone"]
        for scale in (3, 53):
            a = self.forecast([y, x] * scale, opening)[0]
            self.assertEqual(a["strong"], "old hat . [End]")
            self.assertEqual(a["direct"], "big hat . [End]")
            b = self.forecast([x, y] * scale + [x], opening)[0]
            self.assertEqual(b["strong"], "red hat . [End]")

    def test_request_order(self) -> None:
        """Later supplied words cannot affect an earlier decision."""
        q = [
            SOURCE + "\t" + p
            for p in ("the clans", "the clans will", "a completely different start")
        ]
        a = self.forecast(GUARD, q)
        b = self.forecast(GUARD, q[::-1])
        self.assertEqual(a, b[::-1])
        self.assertEqual(a[0], self.forecast(GUARD, q[:1])[0])


class EvaluationTest(unittest.TestCase):
    """Check diagnostics without consulting any corpus."""

    def test_boundaries(self) -> None:
        """Count whole Masses only. Separate End from the last real position."""
        x = ("he", "was", "there")
        y = ("no", "one", "has", "seen", "the", "blue", "horse")
        t = Record(0, x, y, 1, [], ((*y[1:], END),) * len(METHODS))
        self.assertTrue(six(t.actual))
        self.assertFalse(six(t.actual[1:]))
        self.assertTrue(distinct(t.actual, t, Exposure()))
        self.assertFalse(distinct(t.actual, t, Exposure({" ".join(t.actual[:6])})))
        self.assertEqual(
            new_words(("there", "no", "none", "none", "!"), x, t.prefix), {"none"}
        )
        s = Evaluation()
        s.add(t, Exposure())
        self.assertEqual(s.panels["hard"], b"\x01")
        self.assertEqual(s.scores[0].six, 1)
        with self.assertRaises(ValueError):
            read_line((0, x, y, 1), "", "he was there\tno one\n")

    def test_contrast(self) -> None:
        """The two inputs must either both agree or differ in the source."""
        x = ("here", "is", "red")
        y = ("here", "is", "blue")
        self.assertEqual(first_different(x, y), 2)
        self.assertIsNone(first_different(x, x))
        self.assertIsNone(first_different(x, ("here", "is", ".")))
        books: dict[str, list[tuple[str, ...]]] = {"a": [x, x], "b": [x, y]}
        self.assertFalse(list(matched(books, "a", ["b"])))
        with self.assertRaises(ValueError):
            Demand.obtain(books, "a", Pair(("b", 0, 2), ("b", 1, 2)), set())
        self.assertEqual(len(list(directions(None, None, 1, words_only=True))), 30)
        self.assertEqual(
            text(("Do-not", "SING", "!"), words_only=True), ("do-not", "sing")
        )

    def test_blind(self) -> None:
        """Keep one source per packet and apply one vote to identical candidates."""
        questions = [
            Item(str(i), str((i, j)), ("x", "y"), "line")
            for i in range(31)
            for j in range(7)
        ]
        entries = list(packets(questions))
        self.assertEqual(len(entries), 2 * len(questions))
        self.assertEqual(
            len({(e.packet, e.display.source) for e in entries}), len(entries)
        )
        choices = {e.token: "101" for e in entries}
        self.assertEqual(len(adjudicate(entries, choices)), 2 * len(entries))
        with self.assertRaises(ValueError):
            adjudicate(entries, {})
