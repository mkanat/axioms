"""Check exact occurrence ranks, matched subsets and the role of each origin."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import subprocess
import unittest
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.joint.mobility.equal.audit import validate
from ai.training.prose.overlap.replies.joint.mobility.equal.report import (
    METRICS,
    SHAPES,
    Sites,
    Trial,
)
from ai.training.prose.overlap.replies.joint.mobility.equal.run import CODE, RECORD
from ai.training.prose.overlap.replies.joint.mobility.report import MOVE, PAIRS, REQUEST
from ai.training.prose.overlap.replies.joint.run import Case
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.test_overlap import Book


type Pair = tuple[int, int, int, int]
type Witnesses = list[tuple[int, int]]


def direct(rows: Book) -> dict[Pair, Witnesses]:
    """Collect every available placement for each fixed pair using paragraph slices."""
    table: dict[Pair, Witnesses] = defaultdict(list)
    start = 2
    for row in rows:
        for i in range(len(row)):
            for d in range(2, 6):
                segment = row[i : i + d + 1]
                if len(segment) != d + 1:
                    break
                for m in range(1, d):
                    x, y, c = segment[0], segment[m], segment[-1]
                    table[(x, c, d, d - m)].append((start + i, y))
                    table[(y, c, d - m, d)].append((start + i, x))
        start += len(row) + 1
    return table


def expected(items: Witnesses, word: int) -> Sites:
    """Count a specific variable Mass in an ordered sequence of opportunities."""
    seen = [(i, p) for i, (p, w) in enumerate(items, 1) if w == word]
    if not seen:
        return Sites(len(items), 0, 0, 0, 0, 0)
    return Sites(
        len(items), len(seen), seen[0][0], seen[-1][0], seen[0][1], seen[-1][1]
    )


class Equal(unittest.TestCase):
    """Cover every possible six from three Masses, plus absent proposals."""

    def test_scan(self) -> None:
        """Compare with direct first and last sites across many block boundaries."""
        rare = (1 << 20) + 1
        train: Book = [
            (1, 1),
            (2, rare, 1, 2, 1, 1, 2, rare),
            (rare, 2, 1, 2, 1, 2, 1, 1, 1),
            (1,) * 16,
            (rare,),
            (1, 2) * 35,
            (1, rare, 2, 1, rare, rare, 1),
        ]
        table = direct(train)
        rows: Book = list(product((1, 2, rare), repeat=6))
        rows.extend([(1, 1, 7, 2, 1, 1), (1, 1, 2, 1, 1, 7)])
        target = []
        for row in rows:
            for s in SHAPES:
                a, b = PAIRS[s.pair]
                fixed, move = (b, a) if s.role == 0 else (a, b)
                indices = row[fixed], row[5], s.fixed, s.new
                target.append(expected(table.get(indices, []), row[move]))
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / CODE).mkdir(parents=True)
            program = compile_scan(str(CODE / "observe"), folder)
            encode(folder, train)
            save(folder / "words", (x for row in rows for x in row))
            for size in (5, 7, 11, 200):
                subprocess.run(
                    [
                        program,
                        folder / "text",
                        folder / "words",
                        folder / "sites",
                        str(size),
                    ],
                    check=True,
                    capture_output=True,
                )
                self.assertEqual(list(read(RECORD, folder / "sites")), target)
            for record in target:
                validate(record, 5, 200)
            with self.assertRaises(ValueError):
                validate(Sites(5, 2, 1, 3, 8, 9), 5, 200)

    def test_order(self) -> None:
        """Validate the exact subsets by slicing all short sequences of observations."""
        for n in range(9):
            for events in product((0, 1), repeat=n):
                rec = expected(list(enumerate(events, start=2)), 1)
                for limit in range(n + 1):
                    self.assertEqual(
                        rec.restrict(limit),
                        (
                            any(events[:limit]),
                            any(events[n - limit :]),
                            any(events[: (limit + 1) // 2] + events[n - limit // 2 :]),
                        ),
                    )
        with self.assertRaises(ValueError):
            Sites(3, 0, 0, 0, 0, 0).restrict(4)

    def test_geometry(self) -> None:
        """The two orientations must recover the earlier ten displacement sets."""
        offsets = [(a, b) for b in range(2, 6) for a in range(1, b)]
        self.assertEqual(len(set(SHAPES)), 60)
        for i, (x, y) in enumerate(combinations(range(5), 2)):
            for role in (0, 1):
                bits = set()
                for s in SHAPES:
                    if s.pair != i or s.role != role:
                        continue
                    self.assertEqual(s.old, 5 - (x, y)[role])
                    self.assertEqual(s.fixed, 5 - (y, x)[role])
                    d = max(s.fixed, s.new)
                    bits.add(1 << offsets.index((abs(s.fixed - s.new), d)))
                self.assertEqual(sum(bits), REQUEST[i] | MOVE[i][2 - role])

    def test_survival(self) -> None:
        """Require the same retained shapes for both alternative comparisons."""
        q = Case(0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0)
        a = [Sites(9, 9, 1, 9, 2, 10)] * 60
        b = [Sites(4, 4, 1, 4, 2, 5)] * 60
        all_pairs = (1 << 10) - 1
        test = Trial(q, all_pairs, tuple(a), tuple(b))
        self.assertEqual(test.retained(), all_pairs)
        self.assertEqual(test.compare(0), (1,) * len(METRICS))
        self.assertEqual(test.compare(all_pairs), (0, 1, 1, 1, 1) * 2)
        for i, s in enumerate(SHAPES):
            copy = a.copy()
            copy[i] = Sites(9, 1, 3, 3, 4, 4)
            item = test._replace(issued=tuple(copy))
            if s.old == s.new:
                self.assertEqual(item.retained(), all_pairs ^ (1 << s.pair))
            else:
                self.assertEqual(item.retained(), all_pairs)
                counts = item.compare(all_pairs)
                block = counts[s.role * 5 : (s.role + 1) * 5]
                self.assertEqual(block, (0, 1, 1, 2, 2))
                self.assertEqual(
                    item.compare(all_pairs ^ (1 << s.pair)), test.compare(all_pairs)
                )


if __name__ == "__main__":
    unittest.main()
