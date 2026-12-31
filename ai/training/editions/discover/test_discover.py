# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise unlabelled retrieval and score every cross-product of a small fixture."""

from __future__ import annotations

import itertools
import subprocess
import tempfile
import unittest
from array import array
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import ClassVar, override

from ai.training.editions.discover.book_halves import halves
from ai.training.editions.discover.bridges import read, rotate, through
from ai.training.editions.discover.common import (
    compile_study,
    independent,
    project,
    source,
)
from ai.training.editions.discover.endings import change, changes
from ai.training.editions.discover.measure import Card, references
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.multiple import options, write
from ai.training.editions.discover.occurrences import associations, compare, intervals
from ai.training.editions.discover.reading import Alignment, Item, mark, packets
from ai.training.editions.discover.trace import Rule, importance, partners
from ai.training.editions.discover.write import spellings

BASE = (
    "oak red swan near glass",
    "maple red swan near grass",
    "willow red swan beyond river",
    "elm red swan across river",
    "pond red hill deep sky",
    "park red moon high dawn",
)
DUPLICATE = "cloud mist fire"
TEST_A = (
    "",
    "red",
    "red red",
    "red swan",
    "swan red",
    "wings sky",
    "crow swan red",
    "bird red",
    "redred red",
    "azure swan",
)
TEST_B = (
    "",
    "red",
    "black",
    "crow black",
    "black crow",
    "black crow",
    "wings",
    "bird red",
    "redred",
    "azure bird",
)
RULES = (
    "length",
    "words",
    "narrow",
    "order",
    "mirror",
    "literal",
    "letters",
    "gap",
    "edge",
    "reflected",
    "gap_either",
    "flip",
    "point",
)
KEY = "bbe-ylt"


def materialize(path: Path, text: tuple[str, ...]) -> None:
    """Build plain token files including an empty row."""
    path.write_text("".join(s + "\n" for s in text), encoding="utf-8")


def train(tmp: Path) -> Path:
    """Include two identical candidates that must tie on row recovery."""
    folder = tmp / "train"
    folder.mkdir()
    rows = (*BASE, DUPLICATE, DUPLICATE, *(["common words"] * 248))
    other = tuple(
        s.replace("red", "black").replace("swan", "crow") for s in reversed(rows)
    )
    materialize(folder / "bbe.txt", rows)
    materialize(folder / "ylt.txt", other)
    subprocess.run(
        [
            compile_study("discover", tmp),
            folder / "bbe.txt",
            folder / "ylt.txt",
            folder,
        ],
        capture_output=True,
        check=True,
    )
    write(folder)
    compare(folder, KEY)
    return folder


def evaluate(tmp: Path, folder: Path) -> tuple[Path, list[Card]]:
    """Set arbitrary reference labels after the whole table has been written."""
    dest = tmp / "holdout"
    dest.mkdir()
    materialize(dest / "bbe.txt", TEST_A)
    materialize(dest / "ylt.txt", TEST_B)
    materialize(dest / "letters.words", ("red redred", "red red", "red crow"))
    subprocess.run(
        [
            compile_study("write", tmp),
            folder / "bbe.txt",
            folder / "ylt.txt",
            dest / "bbe.txt",
            dest / "ylt.txt",
            folder,
            dest,
            *RULES,
        ],
        capture_output=True,
        check=True,
    )
    cards = [
        Card(
            i,
            (7 * i + 3) % 10,
            "TEST",
            i % 2,
            0,
            0,
            clear=True,
            left_size=2,
            right_size=3,
        )
        for i in range(10)
    ]
    refs = dest / "references"
    references(cards, refs)
    subprocess.run(
        [compile_study("evaluate", tmp), refs, *(dest / rule for rule in RULES)],
        check=True,
    )
    return dest, cards


class Pipeline(unittest.TestCase):
    """Use real discovery, writing and evaluation with no download."""

    train: ClassVar[Path]
    dest: ClassVar[Path]
    cards: ClassVar[list[Card]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once in an isolated folder."""
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        tmp = Path(temporary.name)
        cls.train = train(tmp)
        cls.dest, cls.cards = evaluate(tmp, cls.train)

    def test_origins(self) -> None:
        """Distinct narrow origins suffice. Identical witnesses are tied."""
        rows = list(associations(self.train / "first.rows"))
        self.assertEqual([(i, j) for i, j, _ in rows], [(i, 255 - i) for i in range(6)])
        self.assertEqual(rows[0][2], ((0, 0), (3, 3), (4, 4)))
        self.assertIn(("red", "black"), read(self.train / "edge.words"))
        self.assertIn(("swan", "crow"), read(self.train / "edge.words"))
        self.assertNotIn(("swan", "crow"), read(self.train / "point.words"))
        self.assertIn(("swan", "black"), read(self.train / "opposite.words"))
        self.assertIn(("red", "black"), read(self.train / "point.words"))

    def test_every_position(self) -> None:
        """Check the entire rectangular table against a dense independent alignment."""
        x, y = source(self.dest, KEY)
        weights = importance(*source(self.train, KEY))
        for name in RULES:
            rule = Rule(name, partners(self.train, self.dest, name), *weights)
            scores = array("H", (self.dest / (name + ".bin")).read_bytes())
            expected = [rule.compare(a, b).score for a, b in itertools.product(x, y)]
            self.assertEqual(list(scores), expected, name)

    def test_every_ranking(self) -> None:
        """Include empty lists, ties, repeated spellings, new words and shared addresses."""
        a, b = source(self.dest, KEY)
        weights = importance(*source(self.train, KEY))
        for name in RULES:
            table = ranks(self.dest / (name + ".ranks"), self.cards)
            rule = Rule(name, partners(self.train, self.dest, name), *weights)
            for i, answer in enumerate(table):
                row = [rule.compare(a[i], y) for y in b]
                values = [Fraction(x.score, x.total) for x in row]
                gold = values[answer.answer]
                self.assertEqual(answer.ahead, sum(x > gold for x in values))
                self.assertEqual(answer.equal, values.count(gold))
                winner = (
                    values.index(max(values)) if values.count(max(values)) == 1 else -1
                )
                self.assertEqual(answer.first, winner)
                near = [
                    values[t.right]
                    for t in self.cards
                    if t.chapter == self.cards[i].chapter
                ]
                self.assertEqual(answer.near_ahead, sum(x > gold for x in near))
                self.assertEqual(answer.near_equal, near.count(gold))

    def test_input_independence(self) -> None:
        """A permutation of rows cannot alter the inputs to training or writing."""
        for name, sample in (("bbe", TEST_A), ("ylt", TEST_B)):
            before = self.dest / (name + ".txt")
            after = self.dest / "backwards"
            materialize(after, sample[::-1])
            for panel in ("full", "odd", "even"):
                independent(before, self.dest / "s", panel)
                independent(after, self.dest / "t", panel)
                self.assertEqual(
                    (self.dest / "s").read_bytes(), (self.dest / "t").read_bytes()
                )


class Arithmetic(unittest.TestCase):
    """Probe boundary conditions and controls without a corpus."""

    def test_projection(self) -> None:
        """Fold case before splitting spellings and ignore hidden positions."""
        row = ("Go", "now", ",", "go", "home", ".")
        left = project(row, "even", 0)
        right = project(row, "even", 1)
        self.assertFalse(set(left) & set(right))
        self.assertEqual(Counter(left + right), Counter(project(row, "full", 0)))
        self.assertEqual(left, project(row, "odd", 1))

    def test_position(self) -> None:
        """An extra use of the same Mass can survive an earlier alignment."""
        self.assertEqual(intervals(("a", "a"), ("a", "b"), ((0, 0),)), {("a", "b")})
        self.assertEqual(intervals(("a",), (), ()), set())

    def test_degree(self) -> None:
        """Preserve the number of occurrences of every spelling during rotation."""
        source = {("a", "p"), ("b", "q"), ("c", "s"), ("d", "t")}
        f: Counter[str] = Counter(["p", "q", "s", "t"])
        rotated = rotate(source, f, set())
        self.assertFalse(rotated & source)
        self.assertEqual(Counter(y for _, y in rotated), f)
        self.assertEqual(
            through({("a", "b"), ("a", "d")}, {("b", "c"), ("d", "a")}), {("a", "c")}
        )

    def test_support(self) -> None:
        """One direction can license an additional partner."""
        scores = {("you", "thee"): Fraction(1, 5), ("you", "thou"): Fraction(1, 2)}
        chosen = options(scores)
        self.assertEqual(set(chosen["either"]), set(scores))
        self.assertEqual(chosen["close"], [("you", "thou")])

    def test_letters(self) -> None:
        """Do not count the same letter at both ends."""
        self.assertEqual(change("waiting", "waiteth"), ("ing", "eth"))
        self.assertEqual(
            changes({("running", "ran"), ("playing", "playeth")}), {("ing", "eth"): 1}
        )
        self.assertEqual(
            list(spellings(["class", "road"], ["classes", "rose"])),
            [("class", "classes")],
        )

    def test_books(self) -> None:
        """Related works are removed together in the cross-book comparison."""
        blocks = halves(Counter({"MRK": 6, "MAT": 3, "LUK": 8, "PSA": 15}))
        self.assertEqual(blocks["MRK"], blocks["MAT"])
        self.assertEqual(blocks["LUK"], blocks["MRK"])
        self.assertNotEqual(blocks["PSA"], blocks["LUK"])

    def test_forced(self) -> None:
        """A locally tied pair can lose at the other origins in the row."""
        x, y = ("word", "after"), ("hit", "after", "rival")
        rule = Rule("toy", {("word", "hit"), ("word", "rival")}, {}, 1)
        table = Alignment(0, x, y, rule.compare(x, y), rule)
        self.assertEqual(table.match.score, 2)
        self.assertEqual(table.force(0, 0), 2)
        self.assertEqual(table.force(0, 2), 1)
        self.assertEqual(
            mark(("Word", ",", "after", "."), 1, "after"), "Word , [[after]] ."
        )

    def test_packets(self) -> None:
        """Readers never see two alternatives from the same passage."""
        examples = [
            Item("competing", i, 0, 0, 1, "a", "b", "c", weaker=False)
            for i in range(113)
        ]
        parts = packets(examples)
        self.assertEqual(sum(len(p) for p in parts.values()), 4 * len(examples))
        for group in parts.values():
            self.assertEqual(len(group), len({t.item.row for t in group}))
            self.assertLessEqual(len(group), 32)
