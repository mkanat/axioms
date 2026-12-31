"""Reconstruct mixed-length bags and replay integer certificates on count tables."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from .invert import Counts, observe
from .run import build

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .invert import Row


def binary(limit: int) -> list[Row]:
    """Include every positive length up to limit."""
    return [s for n in range(1, limit + 1) for s in product((1, 2), repeat=n)]


def stuck(bag: Counter[Row], order: int) -> bool:
    """Check exhaustion without following the fast program's removal schedule."""
    if order == 2:
        counts = Counter(w for row in bag.elements() for w in row)
        return min(counts.values(), default=2) > 1
    for h in range(1, order - 1):
        keys = Counter(key for row in bag for key in combinations(enumerate(row), h))
        if 1 in keys.values():
            return False
    return True


class Universal(unittest.TestCase):
    """Invert at the first universally sufficient order."""

    def test_exhaustive(self) -> None:
        """Vary lengths, words, multiplicities and total number of rows."""
        tried = 0
        for n in range(1, 8):
            k = n.bit_length() + 1
            for rows in combinations_with_replacement(binary(3 if n <= 3 else 2), n):
                observed = observe(rows, k)
                self.assertEqual(Counts(observed, k).decode(), Counter(rows))
                tried += 1
        self.assertEqual(tried, 14 + 105 + 560 + 126 + 252 + 462 + 792)

    def test_translations(self) -> None:
        """Compare every requested absolute count with a direct read."""
        rows = [(1,), (1,), (2, 1), (1, 1, 2, 2), (2, 1, 2), (2, 1, 1, 1)]
        oracle = Counts(observe(rows, 4), 4)
        for h in range(4):
            for key in combinations_with_replacement(product(range(5), range(3)), h):
                self.assertEqual(
                    oracle.absolute(key),
                    sum(
                        all((r[i] if i < len(r) else 0) == w for i, w in key)
                        for r in rows
                    ),
                )
        self.assertEqual(
            oracle.relative(((2, 1), (1, 2))), oracle.relative(((0, 1), (-1, 2)))
        )
        self.assertEqual(oracle.relative(((0, 2), (0, 1))), 0)
        self.assertEqual(
            oracle.relative(((0, 2), (0, 2))), sum(r.count(2) for r in rows)
        )
        with self.assertRaisesRegex(ValueError, "one spare"):
            oracle.absolute(((0, 1), (1, 1), (2, 2), (3, 2)))
        self.assertEqual(oracle.decode(), Counter(rows))

    def test_boundary(self) -> None:
        """A real information loss, even with every offset in both directions."""
        a = [(1, 1, 2), (2, 2, 1)]
        b = [(1, 2, 2), (2, 1, 1)]
        self.assertEqual(observe(a, 2), observe(b, 2))
        with self.assertRaisesRegex(ValueError, "universal"):
            Counts(observe(a, 2), 2).decode()
        for rows in [a, b]:
            self.assertEqual(Counts(observe(rows, 3), 3).decode(), Counter(rows))
        self.assertEqual(Counts(Counter(), 2).decode(), Counter())

    def test_placement(self) -> None:
        """Only a unanimous column including absence suffices."""
        a = (3, 1, 1, 2)
        data = Counts(observe([a, a, (3, 1, 1)], 3), 3)
        self.assertEqual(data.placed(((0, 1), (1, 2))), (a, 2))
        with self.assertRaisesRegex(ValueError, "one placement"):
            data.placed(((0, 3), (1, 1)))
        with self.assertRaisesRegex(ValueError, "one type"):
            data.select(((0, 3),))
        with self.assertRaisesRegex(ValueError, "Unknown"):
            data.placed(((0, 4),))


class Certificate(unittest.TestCase):
    """The count table can supply every simulated key and its multiplicity."""

    space: ClassVar[tempfile.TemporaryDirectory[str]]
    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep the compiled program and test data in a private folder."""
        cls.space = tempfile.TemporaryDirectory()
        cls.exe = Path(cls.space.name) / "peel"
        build(cls.exe)

    @classmethod
    @override
    def tearDownClass(cls) -> None:
        """Release the compiled program."""
        cls.space.cleanup()

    def replay(self, rows: Sequence[Row]) -> int:
        """Only use the original rows for observation and comparisons."""
        table = self.exe.with_name("text")
        data = array("I", [0, 0, *(w for r in rows for w in (*r, 0))])
        table.write_bytes(data.tobytes())
        run = subprocess.run(
            [str(self.exe), str(table), "--trace"],
            text=True,
            capture_output=True,
            check=True,
        )
        progress = [
            tuple(map(int, line.split())) for line in run.stdout.splitlines()[1:]
        ]
        keys = [tuple(map(int, line.split())) for line in run.stderr.splitlines()]
        original = Counter(rows)
        recovered: Counter[Row] = Counter()
        for order, left, types, tokens, longest, biggest, _ in progress:
            if order:
                oracle = Counts(observe(rows, order), order)
                for row, n in recovered.items():
                    oracle.remove(row, n)
                for k, *key in keys:
                    if k != order:
                        continue
                    if k == 2:
                        self.assertEqual(len(key), 1)
                        row, copies = oracle.placed(((0, key[0]),))
                        self.assertEqual(copies, 1)
                    else:
                        self.assertLessEqual(len(key) // 2, k - 2)
                        row, copies = oracle.select(
                            tuple(zip(key[::2], key[1::2], strict=True))
                        )
                    oracle.remove(row, copies)
                    recovered[row] += copies
                self.assertEqual(oracle.size, left)
            bag = original - recovered
            self.assertTrue(recovered <= original)
            self.assertEqual((bag.total(), len(bag)), (left, types))
            self.assertEqual(tokens, sum(map(len, bag.elements())))
            self.assertEqual(longest, max(map(len, bag), default=0))
            self.assertEqual(biggest, max(bag.values(), default=0))
            if order:
                self.assertTrue(stuck(bag, order))
        self.assertEqual(recovered, original)
        return progress[-1][0]

    def test_chains(self) -> None:
        """Force removals to unlock other singleton keys in several rounds."""
        self.assertEqual(self.replay([(1, 2), (2, 3), (3, 4), (4, 5), (5, 5)]), 3)
        self.assertEqual(self.replay([(1, 2, 1)] * 3 + [(1, 2)] * 2 + [(1,)] * 3), 3)
        self.assertEqual(self.replay([(1, 2, 1), (2, 3, 1), (3, 4)]), 2)
        for width in range(1, 5):
            self.assertEqual(self.replay(binary(width) * 2), width + 2)

    def test_exhaustion(self) -> None:
        """Compare with a literal fixed point on every binary pair up to length 3."""
        for rows in combinations_with_replacement(binary(3), 2):
            self.replay(list(rows))
