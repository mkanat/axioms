"""Check the independent large-bag verifier, including corrupted certificates."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
import unittest
from array import array
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.allpairs.recover.residual import read
from ai.training.allpairs.recover.run import build

from .run import compact

if TYPE_CHECKING:
    from typing import ClassVar

    from ai.training.allpairs.recover.invert import Row

type Receipt = tuple[int, int, int, int, int, int]
NIL = 2**32 - 1


class Receipts(unittest.TestCase):
    """Compare order-two, single-column and two-column keys."""

    space: ClassVar[TemporaryDirectory[str]]
    where: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the generator and checker separately."""
        cls.space = TemporaryDirectory()
        cls.where = Path(cls.space.name)
        for name in ("proof", "verify"):
            build(cls.where / name, program=f"pg19/{name}.cpp")

    @classmethod
    @override
    def tearDownClass(cls) -> None:
        """Remove the private test directory."""
        cls.space.cleanup()

    def raw(self, rows: list[Row]) -> None:
        """Write the text format of the corpus index."""
        data = array("I", [0, 0])
        for row in rows:
            data.extend((*row, 0))
        (self.where / "text").write_bytes(data.tobytes())

    def verify(
        self, records: list[Receipt] | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Check an exported proof or an explicitly altered one."""
        if records is not None:
            binary = array("I", [x for record in records for x in record])
            (self.where / "tape").write_bytes(binary.tobytes())
        return subprocess.run(
            [str(self.where / "verify"), "text", "tape", "result"],
            cwd=self.where,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_application(self) -> None:
        """An actual order-four residual and its dense renumbering."""
        rows = list(product((1, 4), repeat=3)) * 2
        self.raw([*rows, (5,), (6, 6)])
        subprocess.run(
            [str(self.where / "proof"), "text", "tape"],
            cwd=self.where,
            capture_output=True,
            check=True,
        )
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(read(self.where / "result"), Counter(rows))
        compact(self.where / "result", self.where / "small")
        codes = array("I")
        codes.frombytes((self.where / "small").read_bytes())
        self.assertEqual(set(codes), {0, 1, 2})
        self.assertEqual(codes.count(0), len(rows) + 2)

    def test_bad_column(self) -> None:
        """Check a shared position even with legitimate row references."""
        self.raw([(1, 2), (1, 3)])
        tail = (0, 5, 2, 1, 0, 0)
        self.assertEqual(self.verify([(3, 2, 2, 1, 1, NIL), tail]).returncode, 0)
        self.assertIn("column", self.verify([(3, 2, 2, 1, 0, NIL), tail]).stderr)
        self.assertIn("witness", self.verify([(2, 2, 2, 1, 1, NIL), tail]).stderr)
        self.assertNotEqual(self.verify([(3, 2, 2, 2, 1, NIL), tail]).returncode, 0)

    def test_bad_pair(self) -> None:
        """Each individual label recurs, but only a pair guarantees uniqueness."""
        self.raw([(1, 2, 3), (1, 2, 4), (2, 1, 3)])
        tail: list[Receipt] = [(0, 6, 3, 1, 0, 0), (0, 10, 3, 1, 0, 0)]
        self.assertEqual(self.verify([(4, 2, 3, 1, 0, 2), *tail]).returncode, 0)
        self.assertIn("pair", self.verify([(4, 2, 3, 1, 0, 1), *tail]).stderr)
        self.assertIn("position", self.verify([(4, 2, 3, 1, 0, 3), *tail]).stderr)
        self.assertNotEqual(self.verify(tail).returncode, 0)
