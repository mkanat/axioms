"""Replay real binary layouts for three competing interior translations."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.prose.opening.interior.audit import Replay, ballots, check_file
from ai.training.prose.opening.interior.report import Panel, Trial, groups
from ai.training.prose.opening.interior.run import HERE
from ai.training.prose.opening.ledger import (
    FRAME,
    RECORD,
    SITE,
    WRITTEN,
    Matrix,
    Text,
    decisions,
    numbers,
)
from ai.training.prose.opening.run import compile_cpp

FIRST = (11, 12)
LAST = (13, 14, 15)
QUERY = (88, 89, *FIRST, 30, 1, 2, 3, 31, *LAST)
MIDDLES = ((9, 3, 2, 1, 4), (9, 8, 1, 2, 3, 4, 8), (9, 6, 7, 4))
OLD = (88, 89, 15, 16, 17, 18)
NEW = (88, 89, 25, 26, 27, 28)
Q = len(QUERY) - 1


def prepare_train(folder: Path) -> None:
    """Let the three proposals begin by returning the three distinct Y's."""
    words = array("I", [0, 0])
    starts = array("I")
    sites = bytearray()
    for i, middle in enumerate(MIDDLES):
        starts.append(len(words))
        opening = (50 + i, *FIRST, *middle, *LAST)
        sites.extend(SITE.pack(i, len(opening), 1, 0, 0, 0))
        k = 15 + 10 * i
        words.extend((*opening, 50 + i, *range(k, k + 6), 0))
    starts.append(len(words))
    index = folder / "links" / "index"
    index.mkdir(parents=True)
    (index / "starts").write_bytes(starts)
    (index / "text").write_bytes(words)
    counts = array("I", [0])
    for i in range(64):
        counts.append(counts[-1] + (words.count(i) if i else 0))
    (index / "counts").write_bytes(counts)
    pages = folder / "prose" / "train"
    pages.mkdir(parents=True)
    (pages / "pages").write_bytes(array("I", [7, 8, 9]))
    (folder / "train.letters").write_bytes(bytes([1]) * 64)
    (folder / "frames").write_bytes(FRAME.pack(*FIRST, *LAST, 0, 0, 3))
    (folder / "sites").write_bytes(sites)


def prepare_test(folder: Path) -> None:
    """Prepare an opening with one complete three-way tie."""
    dev = folder / "prose" / "dev"
    dev.mkdir()
    (dev / "starts").write_bytes(array("I", [2, len(QUERY) + 9]))
    (dev / "text").write_bytes(array("I", (0, 0, *QUERY, *NEW, 0)))
    (folder / "dev.letters").write_bytes(bytes([1]) * 100)
    one = folder / "prose" / "literal"
    one.mkdir()
    literal = array("I", [0] * (8 * (len(QUERY) + 6)))
    literal[8 * Q] = 3
    (one / "dev.one").write_bytes(literal)
    stats = (3, 3, 3)
    choice = (1, 1, 0)
    request = (Q, 0, len(QUERY), 0, 3, 2, 2, 3, 0)
    (folder / "dev.votes").write_bytes(
        RECORD.pack(*request, *stats, *choice, 0, 5, 0, *stats, *(choice * 4))
    )
    (folder / "dev.ties").write_bytes(array("I", [Q, 3, 0, 1, 2]))
    (folder / "dev.primary").write_bytes(
        WRITTEN.pack(0, *OLD) + WRITTEN.pack(Q, *OLD) + WRITTEN.pack(Q + 1, *OLD)
    )


class Tests(unittest.TestCase):
    """Compare the positional and spelling-only decisions on the same observations."""

    def test_transfer(self) -> None:
        """Require a genuinely shifted match and preserve unrelated decisions."""
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            prepare_train(root)
            prepare_test(root)
            binary = compile_cpp(HERE / "transfer.cpp", root)
            command = [binary, root, "dev", root, root / "dev"]
            subprocess.run(command, check=True, capture_output=True)
            (decision,) = decisions(root / "dev.votes")
            (vote,) = ballots(root / "dev.ballots")
            replay = Replay(
                Text(root / "links" / "index"),
                Matrix(root),
                Text(root / "prose" / "dev"),
                numbers(root / "prose" / "literal" / "dev.one"),
            )
            replay.check_one(decision, (0, 1, 2), vote)
            check_file(root, root, "dev")
            self.assertEqual(vote.replies[:4], (OLD, NEW, OLD, OLD))
            self.assertEqual((vote.best, vote.left, vote.right), (3, 0, 0))
            q = Trial(
                1, first=True, ballot=vote, left=6, truth=NEW, clear=True, new=True
            )
            self.assertIn("new_origin", set(groups(q)))
            p = Panel()
            p.add(q, full=True)
            self.assertEqual(p.totals["tie"].counts()[5:10], (1, 1, 0, 1, 0))
            self.assertEqual(p.totals["tie"].counts()[10:15], (0, 0, 0, 0, 0))
            # Changing every hidden word cannot change any of the nineteen ballots.
            content = root / "prose" / "dev" / "text"
            content.write_bytes(array("I", (0, 0, *QUERY, *OLD, 0)))
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(list(ballots(root / "dev.ballots")), [vote])
            # A truncated list of training addresses must be rejected.
            (root / "dev.ties").write_bytes(array("I", [Q, 3, 0, 1]))
            bad = subprocess.run(command, check=False, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"Missing tied votes", bad.stderr)
