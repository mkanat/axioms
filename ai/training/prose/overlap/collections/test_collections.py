"""Demand simultaneous witnesses, even when all pairs and contiguous triples tie."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.collections.audit import replay
from ai.training.prose.overlap.collections.report import (
    ACROSS,
    INSIDE,
    Assignments,
    Orders,
)
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.collections.report import Layout
    from ai.training.prose.overlap.test_overlap import Book, Row


def partial(words: Row, places: Row) -> Row:
    """Realize the selected positions with a distinct Mass at each other place."""
    return tuple(
        words[i] if i in places else 99 for i in range(places[0], places[-1] + 1)
    )


def direct(line: Row, train: Book, layout: Layout) -> int:
    """Check every possible starting position in every training paragraph."""
    result = 0
    for bit, (i, j, k) in enumerate(layout.triples):
        if any(
            row[p] == line[i]
            and row[p + j - i] == line[j]
            and row[p + k - i] == line[k]
            for row in train
            for p in range(len(row) - (k - i))
        ):
            result |= 1 << bit
    return result


class Tests(unittest.TestCase):
    """Exercise the same shapes and executable as the published measurements."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once for these small fixtures."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        work = Path(temp.name)
        (work / "collections").mkdir()
        cls.exe = compile_scan("collections/observe", work)

    def evaluate(
        self, work: Path, orders: Book, cross: Book
    ) -> tuple[list[int], list[int]]:
        """Collect all exact co-occurrence decisions from both query types."""
        save(work / "orders", (x for row in orders for x in row))
        save(work / "cross", (x for row in cross for x in row))
        subprocess.run([self.exe, work / "text", work], capture_output=True, check=True)
        left = list(numbers(work / "orders.cells"))
        right = list(memoryview((work / "cross.cells").read_bytes()).cast("Q"))
        return left, right

    def test_shapes(self) -> None:
        """Verify the number of opportunities for each class of relative position."""
        self.assertEqual(
            [m.bit_count() for m in (INSIDE.tight, INSIDE.one, INSIDE.two)], [4, 12, 4]
        )
        self.assertEqual(
            [m.bit_count() for m in (ACROSS.tight, ACROSS.one, ACROSS.two)], [2, 24, 14]
        )
        self.assertEqual(ACROSS.first.bit_count(), 10)
        self.assertEqual((ACROSS.first & ACROSS.tight).bit_count(), 1)

    def test_order(self) -> None:
        """Even four known local triples leave a choice between two orders."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            options: Book = [(1, 2, 3, 4, 5, 6), (1, 3, 2, 5, 4, 6)]
            train: Book = []
            for seq in options:
                train.extend(partial(seq, c) for c in combinations(range(6), 2))
                train.extend(seq[i : i + 3] for i in range(4))
            train.extend(partial(options[0], c) for c in INSIDE.triples)
            encode(work, train)
            scores, _ = self.evaluate(work, options, [])
            self.assertEqual(scores, [direct(q, train, INSIDE) for q in options])
            self.assertEqual(scores[0].bit_count(), 20)
            result = Orders()
            result.record(scores)
            self.assertEqual(result.alone, 1)
            self.assertEqual(result.credit[0], 0.5)
            self.assertEqual(result.credit[4:], [1, 1])
            replay(work / "text", work)

    def test_four_fixed(self) -> None:
        """Only one three-position choice distinguishes the two assignments."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            a, b = (10, 20, 30, 40, 50), (11, 20, 30, 40, 50)
            x, y = (60, 61, 62, 63, 64), (70, 71, 72, 73, 74)
            options: Book = [a + x, b + y, a + y, b + x]
            train: Book = []
            for seq in options:
                train.extend(
                    partial(seq, (i, j)) for i in range(5) for j in range(5, 6 + i)
                )
                train.extend((seq[3:6], seq[4:7]))
            train.append((10, 20, 99, 99, 99, 60))
            encode(work, train)
            _, scores = self.evaluate(work, [], options)
            self.assertEqual(scores, [direct(q, train, ACROSS) for q in options])
            self.assertEqual([b.bit_count() for b in scores], [3, 2, 2, 2])
            result = Assignments()
            result.record(tuple(scores), 4)
            self.assertEqual(result.wins, [0, 1, 0, 1, 1, 1, 0, 1])
            replay(work / "text", work)

    def test_boundaries(self) -> None:
        """A complete span can cross a read buffer but never an End."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            seq = (2, 1, 2, 1, 2, 1)
            raw: array[int] = array("I", [0, 0])
            raw.extend(array("I", [99]) * (4_194_304 - 5))
            raw.extend((0, *seq, 0, 3, 4, 5, 0))
            (work / "text").write_bytes(raw.tobytes())
            scores, _ = self.evaluate(work, [seq, (1, 2, 1, 3, 4, 5)], [])
            self.assertEqual(scores[0].bit_count(), 20)
            self.assertEqual(scores[1].bit_count(), 2)
