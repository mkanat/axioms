"""Test replay on forged traces and on removals with copies."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.allpairs.recover.run import build

from .verify import WORK

if TYPE_CHECKING:
    from collections.abc import Sequence


class Replay(unittest.TestCase):
    """Keep table and trace generation independent of the search."""

    space: ClassVar[tempfile.TemporaryDirectory[str]]
    folder: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once for all cases."""
        WORK.mkdir(parents=True, exist_ok=True)
        cls.space = tempfile.TemporaryDirectory(dir=WORK)
        cls.folder = Path(cls.space.name)
        build(cls.folder / "replay", program="check/replay.cpp")

    @classmethod
    @override
    def tearDownClass(cls) -> None:
        """Remove test artifacts."""
        cls.space.cleanup()

    def replay(
        self, rows: Sequence[tuple[int, ...]], trace: str
    ) -> subprocess.CompletedProcess[str]:
        """Write the integer bag and run a proposed order-three trace."""
        table = self.folder / "text"
        table.write_bytes(
            array("I", [0, 0, *(v for row in rows for v in (*row, 0))]).tobytes()
        )
        return subprocess.run(
            [self.folder / "replay", table, "3", self.folder / "left"],
            text=True,
            input=trace,
            capture_output=True,
            check=False,
        )

    def test_reject(self) -> None:
        """Distinguish repeated occurrences, multiple types and absent matches."""
        for rows, trace in [
            ([(1,), (1,)], "2 1"),
            ([(1, 1)], "2 1"),
            ([(1,), (1, 2)], "3 0 1"),
            ([(1, 1, 1)], "R3 0 1 1 1"),
            ([(1, 2), (2, 1, 2)], "R3 0 1 1 2"),
            ([(1, 2)], "R3 0 2 1 1"),
            ([(1, 2)], "3 0 1 1 2"),
            ([(1, 2)], "4 0 1"),
            ([(1, 2)], "3 0 1\n2 2"),
        ]:
            with self.subTest(rows=rows, trace=trace):
                result = self.replay(rows, trace)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Key ", result.stderr)

    def test_unlock(self) -> None:
        """Use a shifted key with a rare final Mass and keep the exact residual."""
        rows = [(1, 2), (1, 3), (1, 3), (3, 1, 1, 4), (3, 1, 1, 4), (3,), (3,)]
        result = self.replay(rows, "2 2\n3 0 1\nR3 0 1 2 4\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "1\t1\t1\t5\t2\t1\n")
        self.assertEqual((self.folder / "left").read_bytes(), b"2 3\n")
