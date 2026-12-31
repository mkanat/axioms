"""Exercise the compiled counter on fixtures with missing and corrupt decisions."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from itertools import starmap
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.prose.joint.alternatives.check.distinct import PROGRAM, build, read
from ai.training.prose.joint.alternatives.check.pilot import ISSUE, RECORD, SCRATCH
from ai.training.prose.joint.alternatives.check.reference import calculate
from ai.training.prose.joint.alternatives.check.replay import (
    SILENCE,
    Cut,
    Literal,
    Trial,
    View,
)
from ai.training.prose.joint.alternatives.check.test_replay import (
    AUTHOR,
    KEY,
    LETTERS,
    NEW,
    OLD,
    fixtures,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.alternatives.check.replay import Paragraph

STOP = (0,) * 6
ABSTAIN = (SILENCE,) * 6


def write_ids(path: Path, *values: int) -> None:
    """Write little-endian positions."""
    path.write_bytes(pack(f"<{len(values)}I", *values))


def corpus(root: Path) -> list[Paragraph]:
    """Pair whole openings with last-five matches inside and across articles."""
    rows = fixtures(
        (0, (61, *KEY, *AUTHOR), True),
        (0, KEY + OLD, True),
        (0, (60, *KEY, *OLD), False),
        (1, KEY + OLD, True),
        (1, (60, *KEY, *NEW), True),
        (1, KEY + NEW, True),
        (1, KEY + NEW, False),
        (2, KEY + NEW, False),
        (2, (60, *KEY, *OLD), True),
        (3, (62, *KEY, *NEW), True),
        (4, (63, *KEY, *AUTHOR), True),
        (5, (64, *KEY, *AUTHOR), True),
        (6, KEY, True),
        (7, KEY + OLD[:1], True),
    )
    prepare(root, rows)
    return rows


def prepare(root: Path, rows: list[Paragraph]) -> None:
    """Write a complete miniature target and direct literal ledger."""
    target = root / "prose" / "dev"
    direct = root / "prose" / "literal"
    history = root / "links" / "index"
    exposure = root / "prose" / "overlap"
    for folder in (target, direct, history, exposure):
        folder.mkdir(parents=True)
    write_ids(history / "text", 0, 0, *KEY, *OLD, 0)
    text = [0, 0]
    starts = [2]
    overlap = []
    for row in rows:
        text.extend((*row.words, 0))
        starts.append(len(text))
        overlap.extend((int(not row.clear), 0))
    write_ids(target / "text", *text)
    write_ids(target / "starts", *starts)
    write_ids(target / "pages", *(r.page for r in rows))
    write_ids(exposure / "dev.rows", *overlap)
    (target / "letters").write_bytes(bytes(i in LETTERS for i in range(65)))
    token_count = sum(len(r.words) for r in rows)
    (direct / "dev.one").write_bytes(pack("<8I", 5, 1, 1, 6, 1, 6, 1, 0) * token_count)


def assignments(root: Path, rows: list[Paragraph], h: int) -> list[Trial]:
    """Issue full answers including early End, silence and strong literal changes."""
    prior = {63: ABSTAIN, 64: STOP}
    proposed = {62: ABSTAIN, 63: STOP, 64: ABSTAIN}
    joint = bytearray()
    literal = bytearray()
    trials = []
    for row in rows:
        first = row.words[0]
        cut = Cut(row, 5 if first == 1 else 6)
        old = prior.get(first, OLD)
        new = proposed.get(first, NEW)
        if first in prior:
            literal.extend(ISSUE.pack(cut.number, *old))
        joint.extend(ISSUE.pack(cut.number, *new))
        trials.append(Trial(cut, Literal(5, old[:1], old), new[:h]))
    suffix = "six" if h == 6 else "next"
    (root / f"dev.{suffix}").write_bytes(joint)
    (root / "prose" / "literal" / f"dev.strong_{suffix}").write_bytes(literal)
    for name in ("whole", "five"):
        rows_out = View(h, name == "five").evaluate(rows, trials, LETTERS)
        (root / f"{name}.{h}").write_bytes(b"".join(starmap(RECORD.pack, rows_out)))
    return trials


class CounterTest(unittest.TestCase):
    """Write, check, then corrupt miniature complete and five-position ledgers."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the actual verifier once."""
        build()

    @override
    def setUp(self) -> None:
        """Use only temporary files below the audit scratch directory."""
        temp = TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rows = corpus(self.root)

    def run_counter(self, h: int) -> subprocess.CompletedProcess[str]:
        """Apply the large-run branch including replacements of One."""
        return subprocess.run(
            [
                PROGRAM,
                self.root,
                "dev",
                self.root,
                self.root,
                str(h),
                self.root / "out",
                "dev",
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_match(self) -> None:
        """Independently match all cells, including disjoint article subtraction."""
        for h in (1, 6):
            trials = assignments(self.root, self.rows, h)
            result = self.run_counter(h)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                read(self.root / "out"), calculate(self.rows, trials, LETTERS, h)
            )
            for line in result.stdout.splitlines():
                fields = tuple(int(x) for x in line.split("\t")[6:])
                self.assertEqual(fields[1], 2)
                self.assertEqual(fields[4:8], (1, 1, 1, 2))
                self.assertEqual(fields[8], int(h == 1))

    def test_lost_answers(self) -> None:
        """Drop all evidence of a witnessed reply, even its earliest address."""
        assignments(self.root, self.rows, 1)
        path = self.root / "five.1"
        data = bytearray(path.read_bytes())
        first = list(RECORD.unpack_from(data))
        self.assertGreater(first[7], 0)
        self.assertGreater(first[16], 0)
        for pos in (7, 11, 16, 20):
            first[pos] = 0
        RECORD.pack_into(data, 0, *first)
        path.write_bytes(data)
        result = self.run_counter(1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inconsistent witness articles", result.stderr)

    def test_stride(self) -> None:
        """Cover three systematic draws and overlapping article contributors."""
        self.root /= "stride"
        replies = (AUTHOR, OLD, AUTHOR, NEW)
        rows = fixtures(
            *(
                (
                    i // 26,
                    (70 + (i // 21) % 6, 30 + i % 17, 2, 3, 4, 5, *replies[i % 4]),
                    i % 19 != 0,
                )
                for i in range(1051)
            )
        )
        prepare(self.root, rows)
        trials = assignments(self.root, rows, 6)
        result = self.run_counter(6)
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in result.stdout.splitlines():
            self.assertEqual(line.split("\t")[6], "3")
        self.assertEqual(read(self.root / "out"), calculate(rows, trials, LETTERS, 6))

    def test_bad_padding(self) -> None:
        """Reject nonempty words beyond End, even in a first-position ledger."""
        assignments(self.root, self.rows, 1)
        path = self.root / "dev.next"
        data = bytearray(path.read_bytes())
        values = list(ISSUE.unpack_from(data))
        values[2] = 0
        ISSUE.pack_into(data, 0, *values)
        path.write_bytes(data)
        result = self.run_counter(1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid silence or End padding", result.stderr)

    def test_missing_occurrence(self) -> None:
        """Drop matching records from both views without changing their order."""
        assignments(self.root, self.rows, 6)
        for name in ("five.6", "whole.6"):
            path = self.root / name
            data = path.read_bytes()
            path.write_bytes(data[: RECORD.size] + data[2 * RECORD.size :])
        result = self.run_counter(6)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing or extra complete-opening changes", result.stderr)

    def test_non_nested(self) -> None:
        """Reject evidence that could not be a subset of the five-position matches."""
        assignments(self.root, self.rows, 6)
        path = self.root / "whole.6"
        data = bytearray(path.read_bytes())
        fields = list(RECORD.unpack_from(data, RECORD.size))
        fields[3] = 50
        RECORD.pack_into(data, RECORD.size, *fields)
        path.write_bytes(data)
        result = self.run_counter(6)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inconsistent complete-opening witnesses", result.stderr)


if __name__ == "__main__":
    unittest.main()
