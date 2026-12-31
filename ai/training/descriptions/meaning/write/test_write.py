# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""End to end checks of writing on fabricated observations and unknown words."""

from __future__ import annotations

import io
import struct
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.prepare import encode
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import prepare_queries
from ai.training.descriptions.meaning.write.run import PROGRAMS

type Row = tuple[str, str]

PARA = "the Queld from Stone Bay today"
OTHER = "the Queld from Hill today"
PROBES = [
    PARA,
    OTHER,
    "",
    PARA + " with Stonian",
    PARA + " and Stone Bay",
    "Smith from Stone Bay",
    "The man from Stone Bay today and there",
    "the mason from Stone bay today",
    "there was a Queld from Hill today",
    "the Queld from Ridge today",
]


def evidence(root: Path) -> None:
    """Invent a tiny lexicon with known displacements on both sides."""
    rows = [("", "")] * 35
    rows[0] = "the quail from Stone Bay today", "Stonian quail"
    rows[1] = "the quail from Hill today", "Hilic quail"
    rows[2] = "smith", "maker agent"
    rows[3] = "Ridge", "North Ridgean"
    rows[4] = "the guide from Stone Bay today", "Stonian guide"
    rows[9] = "the mason from Stone Bay today", "Stonian mason"
    rows[14] = "a pilot from Stone Bay is elsewhere", "Stonian pilot"
    rows[19] = "the repeated from Stone Bay repeated", "Stonian repeated"
    rows[24] = "the guide from Toran today", "today Torani guide"
    rows[29] = "the mason from Toran today", "today Torani mason"
    rows[34] = "the mason from Stone Bay today", "a local agent"
    encode(rows, root)
    names = (root / "words").read_text(encoding="utf-8").splitlines()

    def ids(words: str) -> list[int]:
        values = [names.index(w) for w in words.split()]
        return values + [0] * (3 - len(values))

    for phase in (1, 2, 3):
        general = root / f"p{phase}"
        factors = general.with_suffix(".f")
        short = general.with_suffix(".fraction")
        for suffix in (".two", ".five", ".joined", ".anywhere", ".ordered", ".oneway"):
            general.with_suffix(suffix).touch()
        with general.open("wb") as a, factors.open("wb") as b, short.open("wb") as c:
            for x, y, arrangement in [
                ("stone bay", "stonian", 5),
                ("smith", "maker agent", 9),
                ("hill", "hilic", 5),
                ("ridge", "north ridgean", 5),
                ("toran", "torani", 5),
            ]:
                if phase == 1 and x == "hill":
                    continue
                rec = (*ids(x), *ids(y), 10, 4, 4, arrangement)
                a.write(struct.pack("<12I", *rec, 1, 8))
                b.write(struct.pack("<3I", 30, 20, 12))
                c.write(struct.pack("<10I", *rec))


def read(path: Path) -> list[Row]:
    """Get the status and proposed tail of every request."""
    rows = path.read_text(encoding="utf-8").splitlines()
    out = []
    for row in rows:
        _, _, status, reply = row.split("\t")
        out.append((status, reply))
    return out


class TestWriting(unittest.TestCase):
    """Exercise the same binaries and request format used for natural articles."""

    folder: ClassVar[Path]
    bank: ClassVar[Path]
    blank: ClassVar[Path]
    tail: ClassVar[Path]
    examples: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build once, including paired observations and independent requests."""
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.folder = root
        cls.bank = root / "bank"
        cls.examples = root / "examples"
        cls.examples.mkdir()
        cls.blank = root / "blank"
        cls.tail = root / "tail"
        (root / "write").mkdir()
        evidence(cls.bank)
        prepare_queries(
            cls.bank, [f"{i}\t0\t{p}\t" for i, p in enumerate(PROBES)], cls.blank
        )
        prepare_queries(
            cls.bank,
            [
                f"0\t1\t{PARA}\tStonian",
                f"0\t2\t{PARA}\tStonian Queld",
                f"1\t1\t{OTHER}\tHilic",
                f"0\t1\t{PARA}\tSomething",
                "9\t2\tthe Queld from Toran now\tnow Torani",
            ],
            cls.tail,
        )
        with redirect_stdout(io.StringIO()):
            run(build("write/observe", root), cls.bank, cls.examples)
            for program in PROGRAMS:
                binary = build("write/" + program, root)
                for directory in (cls.blank, cls.tail):
                    if directory == cls.tail and program == "compose":
                        continue
                    run(
                        binary,
                        cls.bank,
                        cls.examples,
                        directory,
                        directory / program,
                        128,
                    )
            run(
                build("write/admit", root),
                cls.bank,
                cls.examples,
                cls.blank,
                cls.blank / "writer/main.trace",
                cls.blank / "admit",
            )

    def test_intervals(self) -> None:
        """Only positions appearing once in donor prose can move."""
        data = (self.examples / "examples").read_bytes()
        examples = list(struct.iter_unpack("<58I32b", data))
        # Nothing copied from A, B or C even when an observation qualifies.
        self.assertEqual([e[6] for e in examples], [4, 9, 14, 19, 24, 29])
        self.assertEqual([e[59] for e in examples], [-2, -2, -2, 0, 0, 0])

    def test_unknown(self) -> None:
        """A new Mass can fill a recognized position in a complete answer."""
        folder = self.blank / "writer"
        for label in ("main", "direct", "twice", "varying", "placing", "repeat"):
            a = read(folder / (label + ".tsv"))
            self.assertEqual(a[0], ("end", "stonian queld"))
        self.assertEqual(read(folder / "fixed.tsv")[0], ("end", "stonian guide"))
        self.assertEqual(read(folder / "copy.tsv")[0], ("end", "stone bay queld"))
        self.assertEqual(read(folder / "main.tsv")[7], ("end", "stonian mason"))

    def test_filtered_and_absent(self) -> None:
        """Every empty, repeated, absent or contaminated role yields a pass."""
        values = read(self.blank / "writer/main.tsv")
        self.assertEqual(len(values), len(PROBES))
        self.assertEqual(values[1:5], [("pass", "")] * 4)

    def test_known(self) -> None:
        """Stop exactly at End and never reveal a hidden word to a voter."""
        a = read(self.tail / "writer/main.tsv")
        self.assertEqual(
            a[:4], [("end", "queld"), ("end", ""), ("pass", ""), ("pass", "")]
        )
        self.assertEqual(read(self.tail / "writer/raw.tsv")[1], ("pass", ""))

    def test_later_change(self) -> None:
        """Variation applies to the remaining words, ignoring earlier edits."""
        folder = self.tail / "writer"
        self.assertEqual(read(folder / "placing.tsv")[1], ("pass", ""))
        self.assertEqual(read(folder / "placing.tsv")[4], ("end", "queld"))
        self.assertEqual(read(folder / "varying.tsv")[4], ("end", "queld"))
        self.assertEqual(read(folder / "fixed.tsv")[4], ("end", "guide"))

    def test_cross(self) -> None:
        """A neighboring shape places a new partnership without prior donors."""
        folder = self.blank / "cross"
        for label in ("cross", "novel", "multiple", "different"):
            a = read(folder / (label + ".tsv"))
            self.assertEqual(a[1], ("end", "hilic queld"))
        self.assertEqual(read(folder / "direct.tsv")[1], ("pass", ""))
        self.assertEqual(read(folder / "literal.tsv")[1], ("end", "hill queld"))
        self.assertEqual(read(folder / "other.tsv")[1], ("end", "stonian queld"))
        self.assertEqual(read(folder / "frozen.tsv")[1], ("end", "hilic guide"))
        self.assertEqual(read(self.tail / "cross/cross.tsv")[2], ("end", "queld"))
        self.assertEqual(read(folder / "cross.tsv")[9], ("end", "north ridgean queld"))

    def test_population(self) -> None:
        """Adding a donor with X alone changes the available amount of evidence."""
        base = self.blank / "admit"
        self.assertEqual(
            read(base / "partner.tsv"), read(self.blank / "writer/main.tsv")
        )
        observation = next(records(base / "groups.trace"))
        self.assertEqual(observation["source_articles"], "5")
        self.assertEqual(observation["partner_articles"], "4")
        self.assertEqual(observation["same_amount_articles"], "4")
        self.assertEqual(observation["omitted_same_amount_articles"], "4")

    def test_new_twin(self) -> None:
        """Two predicted non-identical intervals can face each other."""
        folder = self.blank / "compose"
        a = read(folder / "both.tsv")
        self.assertEqual(a[5], ("end", "stonian maker agent"))
        self.assertEqual(read(folder / "place.tsv")[1], ("end", "hilic queld"))
        self.assertEqual(read(folder / "first.tsv")[1], ("pass", ""))
        self.assertEqual(read(folder / "reverse.tsv")[0], ("end", "queld stonian"))
        self.assertEqual(read(folder / "mirror.tsv")[6], ("end", "stonian and"))

    def test_request_boundary(self) -> None:
        """Reject a prefix hint inconsistent with its own visible text."""
        with self.assertRaises(ValueError):
            prepare_queries(self.bank, ["0\t1\tnew\t"], self.folder / "reject")


if __name__ == "__main__":
    unittest.main()
