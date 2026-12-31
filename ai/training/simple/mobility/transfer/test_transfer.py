"""Small independent paragraphs with controlled placements."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import csv
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.simple.mobility.transfer import run, score
from ai.training.simple.mobility.transfer.records import (
    MISSING,
    follow,
    receipts,
    words,
)

if TYPE_CHECKING:
    from ai.training.simple.mobility.transfer.records import Receipt

ENGLISH = """\
the red tiny boat carries fruit slowly until dawn .
the red tiny boat carries fruit slowly until dawn .
the red tiny boat carries fruit slowly until dawn .
the red tiny boat carries fruit slowly until dawn .
the red shipping cart waits .
old slow mare leaps old slow mare leaps
one lone flower opens
one lone flower opens
silver tiny boat stops
silver tiny boat stops
a lone bird flies
a lone bird flies
cat sleeps
tie bananas
"""
SIMPLE = """\
this harbor sleeps
that harbor sleeps
there
here
a town
mare sits flower sits bird sits
clear blue harbor breathes
clear blue harbor breathes
green trees stop here
a sleepy place
a long road to town
a long road to town
cat jumps
tie apples
"""
EXCHANGES = """\
tiny boat\tharbor\t1\t4
mare\thorse\t1\t3
flower\trose\t2\t3
bird\tdove\t3\t3
"""
# Supply all spelling masses in the training vocabulary.
EXTRA = "horse sits rose sits dove sits\n"


def training(root: Path) -> None:
    """Make two tiny aligned texts and a hand-supplied exchange table."""
    (root / "train.en.txt").write_text(ENGLISH + "elusive creature\n", encoding="utf-8")
    (root / "train.simple.txt").write_text(SIMPLE + EXTRA, encoding="utf-8")
    tables = root / "mobility"
    for file in (
        "exchanges.tsv",
        "swapped/exchanges.tsv",
        "weak.tsv",
        "skip1/exchanges.tsv",
    ):
        target = tables / file
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(EXCHANGES, encoding="utf-8")
    (tables / "witnesses.tsv").write_text(
        "tiny boat\tharbor\t0\t2\t1\t1\n", encoding="utf-8"
    )


class PlacementTests(unittest.TestCase):
    """Recover full writer answers including their chosen donor positions."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the small C++ binaries once for all examples."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.dest = cls.root / "dest"
        training(cls.root)
        run.setup(cls.root, cls.dest)
        run.prepare_pairs(cls.root, cls.dest)
        cls.writer = run.compile_tool(cls.dest, "writer")
        cls.reporter = run.compile_tool(cls.dest, "score")
        cls.lexicon = words(cls.dest)

    def ask(self, query: str, side: str = "simple") -> list[Receipt]:
        """Ask without a sibling article."""
        (self.root / f"calibrate.{side}.txt").write_text(query + "\n", encoding="utf-8")
        visible = self.dest / "visible"
        run.make_openings(self.root, self.dest, side, "calibrate", visible)
        run.issue(self.writer, self.dest, visible, side)
        return list(receipts(visible))

    def test_transfer(self) -> None:
        """A two-word alternative licenses several continuations from a single origin."""
        left = self.ask("The red harbor carries fruit")
        for d in range(3):
            row = left[2 + d]
            self.assertEqual(row.fields["kept"], 2 + d)
            self.assertEqual(row.fields["right"], d)
            self.assertEqual(row.fields["link"], 0)
            self.assertEqual(row.fields["n"], 4)
            self.assertEqual(row.fields["other_pages"], 3)
            self.assertEqual(row.fields["independent"], 2)
            self.assertEqual(row.fields["backed"], 1)
            self.assertEqual(
                follow(self.dest, "simple", self.lexicon, row.positions["third"]),
                ["carries", "fruit", "slowly", "until", "dawn", ".", "[End]"][
                    d : d + 6
                ],
            )
        self.assertEqual(left[2].fields["gap_count"], 5)
        self.assertEqual(left[2].fields["gap_support"], 4)
        self.assertEqual(
            follow(self.dest, "simple", self.lexicon, left[2].positions["literal"]),
            ["sleeps", "[End]"],
        )

    def test_reverse(self) -> None:
        """Exchange the roles of the two sets of articles."""
        row = self.ask("clear blue tiny boat", "en")[-1]
        self.assertEqual(row.fields["backed"], 1)
        self.assertEqual(
            follow(self.dest, "en", self.lexicon, row.positions["third"]),
            ["breathes", "[End]"],
        )

    def test_mismatches(self) -> None:
        """Unknown last word, short L and a missing second witness."""
        unknown = self.ask("utterly unseen")[-1]
        self.assertEqual(unknown.positions["literal"], 0)
        short = self.ask("some silver harbor")[-1]
        self.assertEqual(short.fields["link"], MISSING)
        repeat = self.ask("old slow horse")[-1]
        self.assertEqual(repeat.fields["n"], 2)
        self.assertEqual(repeat.fields["backed"], 0)
        self.assertEqual(repeat.positions["third"], repeat.positions["literal"])
        self.assertNotEqual(repeat.positions["any_third"], repeat.positions["literal"])

    def test_recursion(self) -> None:
        """Each round is admitted separately from earlier exchanges."""
        second = self.ask("one lone rose")[-1]
        self.assertEqual(second.fields["first_link"], MISSING)
        self.assertEqual(second.fields["second_link"], 2)
        self.assertEqual(second.positions["second"], second.positions["third"])
        self.assertNotEqual(second.positions["second"], second.positions["first"])
        third = self.ask("a lone dove")[-1]
        self.assertEqual(third.fields["second_link"], MISSING)
        self.assertEqual(third.fields["link"], 3)
        self.assertNotEqual(third.positions["second"], third.positions["third"])

    def test_prefix_only(self) -> None:
        """Later tokens, other paragraphs, spelling case and future changes are hidden."""
        both = self.ask("the red harbor carries fruit\n\nthe red harbor now never")
        self.assertEqual(both[:3], both[5:8])
        self.assertEqual(self.ask("ThE RED harbor"), both[:3])
        self.assertEqual(self.ask("unknown zz\nthe red harbor")[-3:], both[:3])

    def test_end_and_order(self) -> None:
        """The requested edition wins ties. End cannot cross the page boundary."""
        rows = self.ask("tie apples")
        self.assertEqual(
            follow(self.dest, "simple", self.lexicon, rows[0].positions["literal"]),
            ["apples", "[End]"],
        )
        self.assertEqual(
            follow(self.dest, "simple", self.lexicon, rows[1].positions["literal"]),
            ["[End]"],
        )
        en = self.ask("tie", "en")[0]
        self.assertEqual(
            follow(self.dest, "en", self.lexicon, en.positions["literal"]),
            ["bananas", "[End]"],
        )

    def test_replay(self) -> None:
        """Count real six-position completions, early End, and contributions per row."""
        self.ask(
            "the red harbor carries fruit slowly until dawn .\n\none lone rose opens"
        )
        visible = self.dest / "visible"
        clean = self.dest / "clean"
        clean.write_text("0\n2\n", encoding="utf-8")
        score.score(self.reporter, self.dest, visible, "simple", clean)
        score.verified(visible / "scored.sha256")
        with (visible / "writer.tsv").open(encoding="utf-8") as f:
            rows = {
                (r["subset"], r["method"], r["base"]): r
                for r in csv.DictReader(f, delimiter="\t")
            }
        base = rows[("all", "third", "literal")]
        self.assertEqual(base["n"], "13")
        self.assertEqual(base["pages"], "2")
        self.assertEqual(base["is_end"], "2")
        self.assertEqual(base["six_real"], "3")
        active = rows[("backed", "third", "literal")]
        self.assertEqual(active["exact"], "5")
        self.assertEqual(active["six"], "1")
        self.assertEqual(active["loss"], "0")
        self.assertEqual(active["helped"], "2")
        self.assertEqual(rows[("new_true_direct", "third", "literal")]["gain"], "2")
        (visible / "answers").write_bytes(b"abcd")
        with self.assertRaisesRegex(ValueError, "Changed decisions"):
            score.verified(visible / "issued.sha256")

    def test_broken_rows(self) -> None:
        """Fail on incomplete or inconsistent data."""
        broken = self.dest / "short"
        broken.write_bytes(b"abc")
        reply = subprocess.run(
            [self.writer, self.dest, broken, "en", self.dest / "unused"],
            check=False,
            capture_output=True,
        )
        self.assertNotEqual(reply.returncode, 0)


if __name__ == "__main__":
    unittest.main()
