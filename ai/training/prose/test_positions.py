# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check article addresses, unknowns, independent openings and paired counts."""

from __future__ import annotations

import csv
import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, NamedTuple, override

from ai.training.completion.index import build as index
from ai.training.prose.pilot import subset
from ai.training.prose.prepare import build, page_rows
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterable

NA = (1 << 32) - 1
type Sequence = tuple[int, ...]
type Answer = dict[str, int]


class Pair(NamedTuple):
    """Answers include End if early. An empty answer means abstention."""

    page: int
    row: int
    left: int
    truth: Sequence
    before: Sequence
    after: Sequence


def plain(cases: list[Pair]) -> Answer:
    """Use explicit sets of correct request numbers at each horizon."""
    ids = list(range(len(cases)))
    result = {
        "n": len(ids),
        "pages": len({c.page for c in cases}),
        "rows": len({c.row for c in cases}),
    }
    for width in (1, 2, 3, 6, 0):
        selected = {i for i in ids if width < 2 or cases[i].left >= width}
        if width >= 2:
            result[f"n{width}"] = len(selected)
        right = [
            {
                i
                for i in selected
                if cases[i].truth[: width or 6]
                == (cases[i].before if k == 4 else cases[i].after)[: width or 6]
            }
            for k in (4, 5)
        ]
        label = str(width) if width else "_full"
        a, b = right
        result["base" + label] = len(a)
        result["trial" + label] = len(b)
        if width in {1, 6}:
            result["win" + label] = len(b - a)
            result["lose" + label] = len(a - b)
            result["diff" + label] = sum(
                cases[i].before[:width] != cases[i].after[:width] for i in selected
            )
        if width == 6:
            totals = [
                sum(int(i in b) - int(i in a) for i in ids if cases[i].page == p)
                for p in {c.page for c in cases}
            ]
            result["pages_up"] = sum(x > 0 for x in totals)
            result["pages_down"] = sum(x < 0 for x in totals)
    return result


def save(path: Path, sequence: Iterable[int]) -> None:
    """Write a small binary table."""
    path.write_bytes(array("I", sequence).tobytes())


def load(path: Path) -> Sequence:
    """Decode small tables as unsigned integers."""
    return tuple(array("I", path.read_bytes()))


def fixture(root: Path) -> None:
    """Place two dev paragraphs in one article and a third beyond an empty page."""
    source = root / "links"
    source.mkdir()
    (source / "train.txt").write_text("A b c D e f . g\n", encoding="utf-8")
    (source / "train.pages").write_text("3\t-\t-\t-\t0\t1\t-\n", encoding="utf-8")
    (source / "train.ids").write_text("3\n", encoding="ascii")
    (source / "dev.txt").write_text(
        "a b c d E f . g\nX b c d e f . y\nx y a b d e f . G\n", encoding="utf-8"
    )
    (source / "dev.pages").write_text(
        "7\t-\t-\t-\t0\t2\t-\n8\t-\t-\t-\t2\t2\t-\n9\t-\t-\t-\t2\t3\t-\n",
        encoding="utf-8",
    )
    (source / "dev.ids").write_text("7\n7\n9\n", encoding="ascii")
    with redirect_stdout(io.StringIO()):
        index(source / "train.txt", source / "index")


def compact(at: int, values: Sequence) -> Sequence:
    """Encode a supplied reply, including abstention."""
    if not values:
        return (at,) + (NA,) * 6
    return (at,) + values + (0,) * (6 - len(values))


class Checks(unittest.TestCase):
    """Compare the compiled counters with explicit sets on the same rows."""

    exe: ClassVar[Path]
    base: Path = Path()
    source: Path = Path()
    prose: Path = Path()

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build once for all examples."""
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = compile_program("score", Path(tmp.name))

    @override
    def setUp(self) -> None:
        """Keep the state of each test separate from all corpora."""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.source = self.base / "links"
        self.prose = self.base / "prose"
        fixture(self.base)
        self.assertEqual(build("train", self.source, self.prose), (1, 1, 8))
        self.assertEqual(build("dev", self.source, self.prose), (3, 3, 25))

    def test_text(self) -> None:
        """Keep first occurrences, case folding and separate End positions."""
        dev = self.prose / "dev"
        self.assertEqual((dev / "new").read_text(encoding="utf-8"), "x\ny\n")
        self.assertEqual(load(dev / "starts"), (2, 11, 20, 30))
        self.assertEqual(load(dev / "pages"), (0, 0, 2))
        self.assertEqual(
            load(dev / "text")[10:23], (0, 9, 2, 3, 4, 5, 6, 7, 10, 0, 9, 10, 1)
        )
        self.assertEqual(
            (dev / "letters").read_bytes(), bytes([0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1])
        )
        subset(self.source, self.base / "sample", "dev", 2)
        self.assertEqual(
            (self.base / "sample" / "dev.ids").read_text(encoding="ascii"), "7\n7\n"
        )
        with self.assertRaisesRegex(ValueError, "intervals"):
            list(page_rows(["1\t-\t-\t-\t1\t2\t-\n"]))

    def make(self) -> list[Pair]:
        """Use every cut in all three rows, with no answer available after X or Y."""
        train = tuple(range(1, 9))
        dev = [train, (9, 2, 3, 4, 5, 6, 7, 10), (9, 10, 1, 2, 4, 5, 6, 7, 8)]
        one: list[int] = []
        seen: list[int] = []
        issued: list[int] = []
        pairs: list[Pair] = []
        for r, para in enumerate(dev):
            for q, x in enumerate(para, 1):
                i = len(pairs)
                truth = ((*para[q:], 0))[:6]
                if x <= 8:
                    one.extend((1, 1, 1, x + 1, 1, x + 1, 1, 0))
                    direct = ((*train[x:], 0))[:6]
                else:
                    one.extend([0] * 8)
                    direct = ()
                if len(para) - q < 6:
                    seen.append(NA)
                else:
                    seen.append(
                        next((k + 2 for k in range(3) if train[k : k + 6] == truth), 0)
                    )
                other = direct
                if i % 3 != 2:
                    other = truth if i % 3 == 0 else ()
                    issued.extend(compact(i, other))
                pairs.append(
                    Pair(0 if r < 2 else 2, r, len(para) - q, truth, direct, other)
                )
        rules = self.prose / "literal"
        rules.mkdir()
        save(rules / "dev.one", one)
        save(rules / "dev.three", [0] * len(one))
        flags = self.prose / "overlap"
        flags.mkdir()
        save(flags / "dev.rows", [2, 0, 0, 0, 0, 0])
        save(flags / "dev.six", seen)
        save(self.base / "issued", issued)
        return pairs

    def score(self, *args: str) -> dict[str, Answer]:
        """Decode labelled columns rather than assuming an output order."""
        out = subprocess.check_output(
            [self.exe, self.base, "dev", "one", *args], text=True
        )
        return {
            row.pop("group"): {k: int(v) for k, v in row.items()}
            for row in csv.DictReader(io.StringIO(out), delimiter=" ")
        }

    def test_compare(self) -> None:
        """Check all paired gains, losses, horizon denominators and article signs."""
        pairs = self.make()
        results = self.score("file", str(self.base / "issued"))
        self.assertEqual(results["all"], plain(pairs))
        self.assertEqual(
            results["issued"], plain([p for i, p in enumerate(pairs) if i % 3 != 2])
        )
        self.assertEqual(results["clear"], plain(pairs[8:]))
        self.assertEqual(results["first_page"], plain([pairs[0], pairs[16]]))
        self.assertEqual(
            results["changed"], plain([p for p in pairs if p.before != p.after])
        )
        self.assertEqual(results["later_row"], plain(pairs[8:16]))
        self.assertEqual(
            results["word"], plain([p for p in pairs if p.truth[0] not in {7, 0}])
        )
        self.assertEqual(
            results["new"], plain([pairs[9], pairs[16], pairs[17], pairs[18]])
        )
        self.assertEqual(
            self.score("three")["all"], plain([p._replace(after=()) for p in pairs])
        )
        save(self.base / "empty", [])
        same = plain([p._replace(after=p.before) for p in pairs])
        self.assertEqual(self.score("file", str(self.base / "empty"))["all"], same)

    def test_corruption(self) -> None:
        """Reject duplicate requests, spurious Masses after End, and non-uniform abstention."""
        self.make()
        path = self.base / "bad"
        for data in [
            (0,) * 14,
            (0, 1, 0, 1, 0, 0, 0),
            (13, NA, 0, 0, 0, 0, 0),
            (0, 11, 0, 0, 0, 0, 0),
        ]:
            save(path, data)
            result = subprocess.run(
                [self.exe, self.base, "dev", "one", "file", path],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
