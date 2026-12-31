"""Check all competing proposal patterns, including crossing a read boundary."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.joint.depth.audit import witnesses
from ai.training.prose.overlap.replies.joint.depth.report import (
    ALL,
    EVIDENCE,
    FAR,
    NEAR,
    SHAPES,
    TIGHT,
    Evidence,
    Outcome,
    panels,
)
from ai.training.prose.overlap.replies.joint.depth.run import WITNESS, Choice
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.test_overlap import Book, Row


def direct(rows: Book) -> dict[tuple[Row, Row], int]:
    """Index every supported projection from each start in the training paragraphs."""
    seen = {}
    first = 2
    for words in rows:
        for i in range(len(words)):
            for shape in SHAPES:
                base = i - shape[0]
                if base + 5 < len(words):
                    key = shape, tuple(words[base + j] for j in shape)
                    seen.setdefault(key, first + i)
        first += len(words) + 1
    return seen


class Proposals(unittest.TestCase):
    """Use direct checks on every six drawn from three known and one new Mass."""

    def test_all(self) -> None:
        """Test every first position and every absence with several input chunk sizes."""
        rare = 1 + (1 << 20)
        data: Book = [
            (1,),
            (2, rare, 2, 1),
            (1, 2, rare, 1, 1, 2, 2, rare, 1, 1, 2),
            (1,) * 9,
            (1, 2) * 7,
            (rare, rare),
        ]
        rows = list(product((1, 2, rare, 4), repeat=6))
        seen = direct(data)
        expected = [
            tuple(seen.get((s, tuple(row[i] for i in s)), 0) for s in SHAPES)
            for row in rows
        ]
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "replies" / "joint" / "depth").mkdir(parents=True)
            exe = compile_scan("replies/joint/depth/observe", folder)
            encode(folder, data)
            save(folder / "words", (v for row in rows for v in row))
            for size in (5, 7, 11, 100):
                command = [
                    exe,
                    folder / "text",
                    folder / "words",
                    folder / "witnesses",
                    str(size),
                ]
                subprocess.run(command, check=True, capture_output=True)
                self.assertEqual(list(read(WITNESS, folder / "witnesses")), expected)
            witnesses(folder / "text", folder)

    def test_masks(self) -> None:
        """Check geometry, shared fixed origins and the balanced comparisons."""
        self.assertEqual(len(set(SHAPES)), 31)
        for i, row in enumerate(SHAPES):
            self.assertEqual(row[-1], 5)
            self.assertEqual(sum(1 << (5 - j - 1) for j in row[:-1]), i + 1)
            self.assertTrue(ALL[len(row)] & (1 << i))
            self.assertEqual(
                bool(TIGHT[len(row)] & (1 << i)), row == tuple(range(row[0], 6))
            )
        for index, group in ((4, NEAR), (0, FAR)):
            for mask in group:
                chosen = [row for j, row in enumerate(SHAPES) if mask & (1 << j)]
                self.assertTrue(all(index in row for row in chosen))
                self.assertEqual(len({len(row) for row in chosen}), 1)
                self.assertEqual(
                    len(
                        {
                            sum(i in row for row in chosen)
                            for i in range(5)
                            if i != index
                        }
                    ),
                    1,
                )
            self.assertEqual([m.bit_count() for m in group], [4, 4, 4, 4, 4, 6, 1])

    def test_preference(self) -> None:
        """Distinguish issued, tied, rival and never-seen readings on identical choices."""
        q = Choice(5, 4, 1, 3, (1, 2, 3, 4, 5), 6, 7)
        own = ALL[2] | NEAR[0] | TIGHT[3]
        rival = ALL[2] | FAR[0] | TIGHT[3]
        e = Evidence(q, own, rival)
        self.assertTrue(e.paired())
        marks = dict(zip(EVIDENCE, e.result(), strict=True))
        self.assertEqual(marks["near3"], 0)
        self.assertEqual(marks["far3"], 2)
        self.assertEqual(marks["tight3"], 1)
        self.assertEqual(marks["all6"], 1)
        actual = Outcome(0, short=True, lexical=False, width=1, subsequent=0)
        self.assertEqual(
            set(panels(e, actual)),
            {"all", "short", "sparse", "tight", "source_article"},
        )
