# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the independent recount, including the competing page votes."""

from __future__ import annotations

import csv
import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.recurrence.after.checks.inventory import UNAVAILABLE, history, prefix
from ai.training.recurrence.after.checks.score import Choice, Pair, Score, Site

FRAME = (10, 11, 12, 13, 14)
X = (21, 22)
TWO: dict[tuple[int, ...], int] = {FRAME: 0, (10, 11, 13, 14, 15): 1}
BASE = {
    "row": "42",
    "cut": "7",
    "w": "2",
    "b": "2",
    "c": "3",
    "frame": "0",
    "move": "15 21 22 8 8 8",
    "move_vote": "3 0 0 1",
}
PROMPT = (*X, *FRAME, *X, 9, 9, 9)
TRAIN = (
    (1, *FRAME, 15, 1, 8, 8, 8, 8, 9, 12, 13, 14, 15, 5, 6, 6),
    (2, 4, *FRAME, 15, 2, 4, 8, 8, 8, 8, 7),
    (3, *FRAME, 15, 3, 8, 8, 8, 8, 7),
    (6, *FRAME, 15, 7, 8, 8, 8, 8, 7),
    (4, *FRAME, 15, 4, 9, 9),
)


def fixture(path: Path) -> None:
    """Two origins, a multiword donor, a duplicate page vote and a nonreturn."""
    out = path / "checks"
    out.mkdir()
    stream = array("I", [0, 0])
    for row in TRAIN:
        stream.extend(row)
        stream.append(0)
    (path / "tokens").write_bytes(stream.tobytes())
    (out / "toy.letters").write_bytes(
        bytes(k in {1, 2, 3, 4, 5, 6, 21, 22} for k in range(23))
    )
    (path / "frames").write_text(
        "10 11 12 13 14 0 6 4\n10 11 13 14 15 6 6 4\n", encoding="ascii"
    )
    for name, q in prefix(BASE, PROMPT, TWO):
        (path / ("toy." + name)).write_text(
            " ".join(map(str, q)) + "\n", encoding="ascii"
        )


def row(folder: Path, file: str) -> dict[str, str]:
    """Read a single replayed answer row."""
    with (folder / "checks" / ("toy." + file)).open(encoding="ascii") as f:
        return next(csv.DictReader(f, delimiter="\t"))


class Replay(unittest.TestCase):
    """Check the source, the independent ballot and the scoring convention."""

    def test_inputs(self) -> None:
        """The two prompts can share an earlier cut and have different lengths."""
        requests = dict(prefix(BASE, PROMPT, TWO))
        self.assertEqual(requests["observed"][10:], PROMPT[:-3])
        self.assertEqual(requests["generated"][10:], (*X, *FRAME, 15, *X))
        self.assertEqual(requests["observed"][8:10], (UNAVAILABLE, 0))
        self.assertEqual(
            dict(prefix(BASE, PROMPT[:7], TWO)), {"generated": requests["generated"]}
        )
        with self.assertRaises(ValueError):
            list(prefix({**BASE, "move": "15 20 22 8 8 8"}, PROMPT, TWO))
        crossing = {**BASE, "move": "1 2 3 4 5 21", "move_vote": "3 0 0 5"}
        self.assertEqual(dict(prefix(crossing, PROMPT, TWO))["generated"][-2:], X)

    def test_order(self) -> None:
        """Reject duplicated cuts and encode skipped leads in order."""
        vocab = {"": 0}
        d = {"row": "1", "cut": "2"}
        source = ["Skipped", "NEW skipped"]
        self.assertEqual(list(history(iter(source), iter([d]), vocab)), [(d, (2, 1))])
        with self.assertRaises(ValueError):
            list(history(iter(source), iter([d, d]), vocab))

    def test_earlier_error(self) -> None:
        """A superficially correct continuation earns nothing after a wrong X."""
        a = Choice((1, 2, 3, 4, 5, 6), tied=False)
        b = Choice((1, 2, 3), tied=False)
        t = Site(1, 2, 1, reached=False, answer=a.reply)
        s = Score()
        pair = Pair()
        s.add(t, a, b)
        pair.add(t, b, a)
        self.assertEqual((s.one, s.six, s.different), (0, 0, 1))
        self.assertEqual(pair.counts(), (1, 0, 0, 0, 0))
        t = t._replace(reached=True)
        pair.add(t, b, a)
        pair.add(t, a, b)
        self.assertEqual(pair.counts(), (3, 1, 1, 0, 0))
        self.assertFalse(t._replace(answer=(1, 2, 3, 4, 5, 0)).six)

    def test_replay(self) -> None:
        """Tally the fixture without calling the training or writing pipeline."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fixture(root)
            binary = root / "replay"
            code = Path(__file__).with_name("replay.cpp")
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    code,
                    "-o",
                    binary,
                ],
                check=True,
            )
            subprocess.run(
                [binary, root / "tokens", root / "frames", root, "toy"],
                capture_output=True,
                check=True,
            )
            g = row(root, "generated.next")
            self.assertEqual((g["b"], g["c"]), ("2", "4"))
            self.assertEqual(g["first"], "8 8 8 8 9 12")
            self.assertEqual(g["voters"], "8 8 8 8 7 0")
            self.assertEqual(g["voters_vote"], "2 0 2")
            self.assertEqual(g["renew_vote"], "2 0 8")
            self.assertEqual(
                [g[k + "_n"] for k in ("voters", "same", "span", "renew", "mask")],
                ["3", "4", "6", "4", "6"],
            )
            o = row(root, "observed.next")
            self.assertEqual((o["b"], o["c"], o["renew_vote"]), ("0", "0", "0 0 -1"))
            self.assertEqual((o["span_vote"], o["span_col_vote"]), ("1 1 0", "1 1 2"))
            self.assertEqual(row(root, "observed.reverse")["span_vote"], "1 1 5")
            self.assertEqual(row(root, "observed.early")["span_vote"], "1 1 0")
            self.assertEqual(row(root, "observed.late")["span_vote"], "1 1 1")
            self.assertEqual(row(root, "generated.late")["mask_n"], "5")


def index(root: Path) -> None:
    """Create four pages with the same four-word suffix and divergent endings."""
    front = (2, 3, 4, 5, 6, 7, 8, 9)
    rows = (
        (1, *front, 10, 11),
        (5, *front, 10, 11),
        (8, *front, 12, 11),
        (1, *front, 12, 1, *front, 12, 11),
    )
    text = [0, 0]
    starts = []
    for line in rows:
        starts.append(len(text))
        text.extend(line)
        text.append(0)
    starts.append(len(text))
    counts = [0]
    positions = []
    for k in range(max(text) + 1):
        where = [i for i, x in enumerate(text) if x == k and k]
        positions.extend(
            sorted(
                where, key=lambda i: (text[i - 1], text[i - 2] if text[i - 1] else 0)
            )
        )
        counts.append(len(positions))
    for name, items in (
        ("text", text),
        ("positions", positions),
        ("counts", counts),
        ("starts", starts),
    ):
        (root / name).write_bytes(array("I", items).tobytes())


class Literal(unittest.TestCase):
    """Test differing counts of positions, pages and supported new words."""

    def test_controls(self) -> None:
        """Three hits on two pages cannot justify extending an aligned suffix."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "checks").mkdir()
            index(root)
            binary = root / "literal"
            code = Path(__file__).with_name("literal.cpp")
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    code,
                    "-o",
                    binary,
                ],
                check=True,
            )
            (root / "toy.observed").write_text(
                "0 6 1 0 0 2 3 0 0 0 5 5 1 2 3 4 5\n", encoding="ascii"
            )
            (root / "toy.generated").write_text(
                "1 6 1 0 0 2 3 0 0 1 11 7 8 9 10 10 11\n"
                "2 6 1 0 0 2 3 0 0 1 13 7 8 9 10 10 13\n",
                encoding="ascii",
            )
            subprocess.run([binary, root, root, "toy"], capture_output=True, check=True)
            with (root / "checks" / "toy.suffix.tsv").open(encoding="ascii") as data:
                a, b, c = csv.DictReader(data, delimiter="\t")
            self.assertEqual((a["width"], a["sites"], a["pages"]), ("4", "5", "4"))
            self.assertEqual(a["whole"], "6 7 8 9 10 11")
            self.assertEqual(a["column"], "6 7 8 9 12 11")
            self.assertEqual(a["refresh"], "6 7 8 9 12")
            self.assertEqual((b["row"], b["width"], b["whole"]), ("1", "1", "0"))
            self.assertEqual((c["row"], c["width"], c["whole"]), ("3", "0", ""))
            e = row(root, "suffix.evidence")
            self.assertEqual((e["whole_ties"], e["whole_origin"]), ("2", "6"))
            self.assertEqual(e["refresh_widths"], "4 5 6 7 8")
