"""Check source boundaries, every interval, alternative partitions and overlaps."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.audit import UNAVAILABLE, Records
from ai.training.prose.overlap.replies.assembly import (
    BIT,
    SETS,
    available,
    minimum,
    width,
)
from ai.training.prose.overlap.replies.exact import Matches, Openings
from ai.training.prose.overlap.test_overlap import encode, oracle, save


class AssemblyTest(unittest.TestCase):
    """Distinguish the best partition from support for every adjacent window."""

    def test_sets(self) -> None:
        """Independently optimize with successive shortest prefix lengths."""
        rows: list[tuple[int, ...]] = [(1, 2, 1, 2, 3, 2, 1), (1, 1, 1), (3, 1)]
        known = oracle(rows, set(range(1, 7)))
        text = memoryview(array("I", (v for row in rows for v in (*row, 0))))
        for q in product((1, 2, 3, 4), repeat=6):
            mask = available(text, q)
            self.assertEqual(mask, sum(BIT[(i, j)] for i, j in SETS if q[i:j] in known))
            best = [0]
            for j in range(1, 7):
                best.append(
                    min((1 + best[i] for i in range(j) if q[i:j] in known), default=10)
                )
            self.assertEqual(minimum(mask), best[-1] if best[-1] <= 6 else 0)
            largest = max(
                (
                    k
                    for k in range(1, 7)
                    if all(q[i : i + k] in known for i in range(7 - k))
                ),
                default=0,
            )
            self.assertEqual(width(mask), largest)

    def test_disjoint(self) -> None:
        """Overlapping successes can be distinct and in the same article."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "prose" / "dev"
            out = path.parent / "overlap"
            article = tuple(range(1, 14))
            encode(path, [article, (1, 2, 3, 4, 5, 6)])
            save(path / "pages", [0, 0])
            (path / "letters").write_bytes(bytes([1] * 14))
            save(root / "links" / "index" / "counts", [0] * 15)
            save(out / "dev.six", [0] * 7 + [UNAVAILABLE] * 12)
            save(out / "dev.rows", [0] * 4)
            save(out / "dev.starts", [UNAVAILABLE] * 2)
            openings = Openings(Records(root, "dev"))
            matches = Matches(openings)
            for i in range(7):
                matches.record(i, article[i + 1 : i + 7], 3)
            self.assertEqual(matches.disjoint, 2)
            self.assertEqual(len(matches.cases), 7)
            self.assertEqual(len(matches.articles), 1)
            self.assertTrue(openings.previously_seen(1, 16, article[:6]))
            self.assertFalse(openings.previously_seen(0, 7, article[:6]))
            self.assertTrue(openings.previously_seen(0, 8, article[:6]))
