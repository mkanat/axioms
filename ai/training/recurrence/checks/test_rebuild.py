"""Exercise both audits on a miniature hand-counted corpus."""
# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path
from typing import override

from ai.training.completion.index import Index
from ai.training.recurrence.checks.limits import Match, literal_support, moved_support
from ai.training.recurrence.checks.pages import decide
from ai.training.recurrence.checks.rebuild import rebuild_queries, rebuild_train

TRAIN = """Red is film in the world by Red with new words here is film in the world by Blue Sky with new words here
Blue Sky is film in the world by Blue Sky with new words here
Green is film in the world by Green with new words here
Black is film in the world by Green with new words here
"""
DEV = "Silver Moon is film in the world by blue\n"
FRAMES = "2 3 4 5 6 0 5 3\n2 3 5 6 7 5 5 3\n"
REQUESTS = "0 7 16 17 2 3 4 5 6 1 2 0\n0 8 16 17 2 3 4 5 6 7 1 2 1\n"


def write_index(folder: Path) -> None:
    """Write the prepared files and their known spelling order."""
    destination = folder / "index"
    destination.mkdir()
    words = [
        "",
        "red",
        "is",
        "film",
        "in",
        "the",
        "world",
        "by",
        "with",
        "new",
        "words",
        "here",
        "blue",
        "sky",
        "green",
        "black",
    ]
    text = [0, 0]
    starts = [2]
    for line in TRAIN.lower().splitlines():
        text.extend(words.index(w) for w in line.split())
        text.append(0)
        starts.append(len(text))
    counts = [0, 0]
    for k in range(1, len(words)):
        counts.append(counts[-1] + text.count(k))
    for name, entries in [("text", text), ("starts", starts), ("counts", counts)]:
        (destination / name).write_bytes(array("I", entries).tobytes())
    (destination / "words").write_text("\n".join(words) + "\n", encoding="utf-8")
    (folder / "characters").write_bytes(bytes([0] + [1] * 15))
    positions = sorted(
        (i for i, word in enumerate(text) if word),
        key=lambda i: (text[i], text[i - 1], text[i - 2] if text[i - 1] else 0),
    )
    (destination / "positions").write_bytes(array("I", positions).tobytes())
    sites = [
        (0, 6, 1, 1),
        (0, 17, 1, 6),
        (1, 7, 2, 1),
        (2, 6, 1, 1),
        (3, 6, 1, 6),
        (0, 7, 1, 0),
        (0, 18, 1, 6),
        (1, 8, 2, 0),
        (2, 7, 1, 0),
        (3, 7, 1, 6),
    ]
    (folder / "sites").write_bytes(
        array("I", (x for site in sites for x in site)).tobytes()
    )


def answers() -> str:
    """Count the three distinct repetitions and the fourth dissenting row."""
    # The second cut allows equal-length extensions at either end.
    rows = [
        ("0 7 0 2 2 3 5 4 3 5 3", "7 12 13 8 9 10", "7 16 17 8 9 10", "0 1", "1 6"),
        ("0 8 1 2 2 4 5 4 3 5 3", "12 13 8 9 10 11", "16 17 8 9 10 11", "5 0", "6 6"),
    ]
    result = ["header"]
    for metadata, raw, moved, origin, unaltered in rows:
        expected = [
            *metadata.split(),
            *([raw, f"2 1 {unaltered}"] * 2),
            *([moved, f"3 0 {origin}"] * 4),
            raw,
            raw,
        ]
        result.append("\t".join(expected))
    return "\n".join(result) + "\n"


class TestReplay(unittest.TestCase):
    """Check input equality, leakage guards and writer provenance."""

    @override
    def setUp(self) -> None:
        """Create a small ledger that also covers a previously unseen X."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, body in {
            "train.txt": TRAIN,
            "train.ids": "56\n34\n128\n75\n",
            "dev.txt": DEV,
            "dev.ids": "90\n",
            "dev.new": "silver\nmoon\n",
            "frames": FRAMES,
            "dev.cuts": "0 7\n0 8\n",
            "dev.requests": REQUESTS,
            "dev.tsv": answers(),
        }.items():
            (self.folder / name).write_text(body, encoding="utf-8")
        write_index(self.folder)

    def test_exact(self) -> None:
        """Accept the full fixture."""
        rebuild_train(self.folder, self.folder)
        rebuild_queries("dev", self.folder, self.folder)

    def test_presence(self) -> None:
        """Count a spelling shared by a literal and a substituted answer."""
        index = Index(self.folder / "index")
        sites = memoryview((self.folder / "sites").read_bytes())[:80]
        prefix = (12, 13, 2, 3, 4, 5, 6)
        answer = (7, 12, 13, 8, 9, 10)
        fields = {"w": "2", "b": "2", "c": "3", "sites": "5"}
        self.assertEqual(literal_support(index, prefix[2:] + answer), 2)
        self.assertEqual(literal_support(index, (*prefix[2:], 7, 16, 17, 8, 9, 10)), 0)
        self.assertEqual(
            moved_support(index, sites, prefix, answer, fields), Match(3, 2)
        )
        self.assertEqual(
            moved_support(index, sites, (16, 17, *prefix[2:]), answer, fields),
            Match(1, 1),
        )

    def test_vote(self) -> None:
        """A return needs two votes while a competing tie remains permissible."""
        item = {"x_suffix": "earlier", "x_move": "other", "x_votes": "2 1 7 2 1 5 3"}
        decision = decide(item, "x")
        self.assertEqual(decision.mixed, "other")
        self.assertEqual(decision.tied, "both_ties")
        for votes in ("2 0 7 1 0 5 0", "2 0 7 5 0 5 6"):
            item["x_votes"] = votes
            self.assertEqual(decide(item, "x").mixed, "earlier")

    def test_change(self) -> None:
        """Reject a one-token difference in the training data."""
        (self.folder / "train.txt").write_text(
            TRAIN.replace("Black", "Red"), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "Incorrect batch"):
            rebuild_train(self.folder, self.folder)

    def test_overlap(self) -> None:
        """Reject a shared page across partitions."""
        (self.folder / "dev.ids").write_text("75\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "page in training"):
            rebuild_queries("dev", self.folder, self.folder)

    def test_leak(self) -> None:
        """Fail when the writer can see one token after the cut."""
        (self.folder / "dev.requests").write_text(
            REQUESTS.replace("6 1 2 0", "6 7 1 2 0"), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "Mismatch in requests"):
            rebuild_queries("dev", self.folder, self.folder)

    @unittest.skipUnless(shutil.which("g++"), "C++20 compiler needed for ledger replay")
    def test_binary(self) -> None:
        """Check both C++ scans including a moved phrase of a different width."""
        for program in ["count", "decisions"]:
            out = self.folder / program
            cpp = Path(__file__).with_name(program + ".cpp")
            subprocess.run(["g++", "-std=c++20", cpp, "-o", out], check=True)
            command = [out, self.folder, self.folder]
            if program == "decisions":
                command.append(Path("dev"))
            finished = subprocess.run(
                command, check=True, capture_output=True, text=True
            )
            self.assertIn("0 with no mutually distinct triple", finished.stdout)

    @unittest.skipUnless(shutil.which("g++"), "C++20 compiler needed for ledger replay")
    def test_cap(self) -> None:
        """The second occurrence in Red's page supplies a competing literal vote."""
        end = self.folder / "suffix"
        end.mkdir()
        (end / "dev.tsv").write_text(
            "header\n0\t7\t5\t5\t4\t7 12 13 8 9 10\n0\t8\t6\t5\t4\t12 13 8 9 10 11\n",
            encoding="utf-8",
        )
        (end / "dev.evidence").write_text(
            "header\n0\t7\t2\t2\t18\n0\t8\t2\t2\t19\n",
            encoding="utf-8",
        )
        out = self.folder / "sensitivity"
        cpp = Path(__file__).with_name("sensitivity.cpp")
        subprocess.run(["g++", "-std=c++20", cpp, "-o", out], check=True)
        predictions = self.folder / "caps"
        subprocess.run(
            [out, self.folder, self.folder, end, "dev", predictions],
            check=True,
            capture_output=True,
        )
        row = predictions.read_text(encoding="utf-8").splitlines()[1].split("\t")
        self.assertEqual(row[2], "7 12 13 8 9 10")
        self.assertEqual(row[5], "7 14 8 9 10 11")
        self.assertEqual(row[8], row[2])
        self.assertEqual(row[11], row[5])
        self.assertEqual(row[4].split()[3], "3")
        self.assertEqual(row[10].split()[3], "2")
