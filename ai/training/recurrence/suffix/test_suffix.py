"""Replay literal suffix searches on small explicit lead matrices."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Use the standard library.

from __future__ import annotations

import contextlib
import csv
import io
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.recurrence.suffix.audit import ledger, split, verify
from ai.training.recurrence.suffix.every import measure
from ai.training.recurrence.suffix.score import release

ROWS = (
    "often near the sea red bird",
    "once near the sea red hill",
    "before near the sea red sea",
    "once near the sea blue crab",
    "never near the sea blue crab",
    "pick red fruit",
    "try red fruit",
    "get red fruit",
    "high on hills red bird",
    "high on hills red hill",
    "high on hills white rabbit",
    "one four five six first one four five six second",
    "one four five six last",
    "two four five six third",
    "III alpha beta gamma",
    "II alpha beta gamma",
    "I alpha beta gamma",
    "one two three trial late",
    "one two three trial late",
    "one two three trial late",
    "three trial late now",
)

type Row = dict[str, str]


class Suffix(unittest.TestCase):
    """Use the actual C++20 scanner and independently replay all three controls."""

    index: ClassVar[Index]
    work: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build a private index and executable, without downloaded text."""
        cls.work = Path(cls.enterClassContext(TemporaryDirectory()))
        train = cls.work / "train"
        train.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            build(train, cls.work)
        cls.index = Index(cls.work)
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                Path(__file__).with_name("write.cpp"),
                "-o",
                cls.work / "run",
            ],
            check=True,
        )

    def write(self, *prompts: str, all_cuts: bool = False) -> list[Row]:
        """Encode unknown tokens after all training tokens."""
        req = self.work / "input"
        with req.open("w", encoding="ascii") as out:
            for i, p in enumerate(prompts):
                words = [
                    self.index.ids.get(w, len(self.index.words)) for w in p.split()
                ]
                print(i, len(words), *words, file=out)
        flags = ["--all"] if all_cuts else []
        subprocess.run(
            [self.work / "run", self.work, req, self.work / "out", *flags], check=True
        )
        with (self.work / "out.tsv").open(encoding="ascii") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    def words(self, answer: str) -> tuple[str, ...]:
        """Decode row End as an empty string."""
        return tuple(self.index.words[x] for x in split(answer))

    def test_arms(self) -> None:
        """Whole votes for blue, column keeps red witnesses and refresh reopens."""
        (a,) = self.write("again near the sea")
        self.assertEqual((a["width"], a["pages"]), ("3", "5"))
        self.assertEqual(self.words(a["whole"]), ("blue", "crab", ""))
        self.assertEqual(self.words(a["column"]), ("red", "bird", ""))
        self.assertEqual(self.words(a["refresh"]), ("red", "bird"))

    def test_new_suffix(self) -> None:
        """Writing red leaves two witnesses and brings in other uses of red."""
        (a,) = self.write("high on hills")
        self.assertEqual(self.words(a["column"]), ("red", "bird", ""))
        self.assertEqual(self.words(a["refresh"]), ("red", "fruit", ""))

    def test_support_is_pages(self) -> None:
        """Three sites on two pages do not license an extra token."""
        (a,) = self.write("one four five six")
        self.assertEqual((a["width"], a["sites"], a["pages"]), ("3", "4", "3"))
        self.assertEqual(self.words(a["whole"])[0], "first")
        self.assertEqual(self.words(a["refresh"]), ("first",))

    def test_end(self) -> None:
        """Do not read across a row boundary even when a longer match is requested."""
        a, b = self.write("alpha beta gamma", "one two three trial late")
        self.assertEqual(self.words(a["column"]), ("",))
        self.assertEqual(self.words(a["refresh"]), ("",))
        self.assertEqual(b["width"], "5")
        self.assertEqual(self.words(b["whole"]), ("",))

    def test_abstain(self) -> None:
        """A rare final Mass cannot prompt a three-page response."""
        for row in self.write("one four five six second", "unknown", all_cuts=True):
            self.assertEqual((row["width"], row["column"], row["whole"]), ("0", "", ""))

    def test_order(self) -> None:
        """Reusing narrowed subranges cannot change a later answer."""
        prompts = (
            "alpha beta gamma",
            "not one two three trial late",
            "three trial late",
            "once near the sea",
            "one four five six",
        )
        first = self.write(*prompts)
        second = self.write(*prompts[::-1])
        for a, b in zip(first, reversed(second), strict=True):
            self.assertEqual({**a, "row": b["row"]}, b)
        claims, abstained = ledger(self.work / "input", self.work / "out")
        for k, c in claims.items():
            verify(self.index, k, c)
        self.assertIn(self.index.ids["first"], abstained)

    def test_targets(self) -> None:
        """An abstention has no End, and a correct early End is never six real words."""
        a, b = self.write("alpha beta gamma", "never", all_cuts=True)
        counts: Counter[str] = Counter()
        for row in (a, b):
            measure(counts, ("",), row, self.index.words)
        self.assertEqual(counts["cuts"], 2)
        self.assertEqual(counts["full_whole"], 1)
        self.assertEqual(counts["correct_end_column"], 1)
        self.assertEqual(counts["real_6_whole"], 0)

    def test_change(self) -> None:
        """The two column writers are identical until a new suffix is needed."""
        trace = {
            "refresh_widths": "3 4 2",
            "refresh_votes": "7 2 3",
            "refresh_sites": "9 7 10",
        }
        self.assertEqual(release(trace, (1, 2, 3), (1, 2, 4)), 2)
        with self.assertRaisesRegex(ValueError, "before"):
            release(trace, (1, 2, 3), (1, 4, 4))
