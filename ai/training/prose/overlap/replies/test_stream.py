"""Require the streamed piece widths to agree with every direct first witness."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.stream import FIELDS, INTERVALS, verify, width
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, oracle

if TYPE_CHECKING:
    from ai.training.prose.overlap.test_overlap import Book


class PiecesTest(unittest.TestCase):
    """Exercise every possible reply over three known and one absent Mass."""

    def test_all(self) -> None:
        """Verify first occurrence and absences when prefixes can repeat."""
        rows: Book = [
            (1, 2, 3),
            (1, 2, 1, 2, 2, 3, 1),
            (2, 1, 2, 1, 2, 3),
            (1, 2, 3, 2, 1, 2, 3),
            (3, 3, 3, 3, 3, 3, 3),
        ]
        known = oracle(rows, set(range(1, 7)))
        with TemporaryDirectory() as temp:
            work = Path(temp)
            encode(work, rows)
            (work / "replies").mkdir()
            with (work / "questions").open("wb") as stream:
                for q in product(range(1, 5), repeat=6):
                    stream.write(SIX.pack(*q))
            subprocess.run(
                [
                    compile_scan("replies/contiguous", work),
                    work / "text",
                    work / "questions",
                    work / "hits",
                ],
                check=True,
            )
            verify(work / "text", work)
            for reply, hits in zip(
                read(SIX, work / "questions"), read(FIELDS, work / "hits"), strict=True
            ):
                expected = tuple(known.get(reply[a:b], 0) for a, b in INTERVALS)
                self.assertEqual(hits, expected)
                longest = max(
                    (
                        k
                        for k in range(1, 7)
                        if all(reply[a : a + k] in known for a in range(7 - k))
                    ),
                    default=0,
                )
                self.assertEqual(width(reply, hits, 4), longest)
