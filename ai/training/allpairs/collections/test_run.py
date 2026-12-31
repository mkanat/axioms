"""Check discovery and placement on finite examples."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING

from .run import Index, Slot, assignment

if TYPE_CHECKING:
    from .run import Span


class DiscoveryTest(unittest.TestCase):
    """Check closure independently of suffix order."""

    def test_exhaustive(self) -> None:
        """Match every cut and occurrence, including overlaps and row edges."""
        rows: list[Span] = [
            *product("ab", repeat=5),
            tuple("aaaaa"),
            tuple("abc"),
            tuple("ab"),
            (),
        ]
        index = Index(rows)
        occurrences: dict[Span, list[tuple[int, int, int]]] = defaultdict(list)
        for r, row in enumerate(rows):
            for i in range(len(row)):
                for j in range(i + 1, len(row) + 1):
                    occurrences[row[i:j]].append((r, i, j))
        live = {s for s, hits in occurrences.items() if len(s) == 1 or len(hits) > 1}
        self.assertEqual(set(index.nodes), live)
        for s, hits in occurrences.items():
            self.assertEqual(index.count(s), len(hits))
            if s in live:
                self.assertEqual(sorted(index.occurrences(s)), hits)
        self.assertEqual(index.nodes[tuple("aaaa")].cuts, (1, 2, 3))
        self.assertEqual(index.count(tuple("aaaaaa")), 0)
        self.assertEqual(index.levels[-1], [0] * 4)

    def test_root_only(self) -> None:
        """A recurrent unit can have diverse edges but no qualifying tree."""
        index = Index([tuple("xabcx"), tuple("yabcy")])
        node = index.nodes[tuple("abc")]
        self.assertTrue(node.diverse)
        self.assertFalse(node.passes)
        self.assertEqual(index.levels[-1], [0] * 4)

    def test_crossing(self) -> None:
        """Exhaustive crossing counts by direct enumeration of row windows."""
        rows: list[Span] = [tuple("aabaaba"), tuple("ababaa")]
        index = Index(rows)
        slots = (Slot(0, 2, tuple("baa")), Slot(1, 1, tuple("ba")))
        for swap in (True, False):
            scores, _ = assignment(index, rows, slots, swap=swap)
            expected: list[tuple[int, int]] = []
            for query, answer in zip(
                slots, slots[::-1] if swap else slots, strict=True
            ):
                row = rows[query.row]
                for left, right in (
                    (row[: query.start], answer.fill),
                    (answer.fill, row[query.start + len(query.fill) :]),
                ):
                    for i, j in product(range(len(left)), range(1, len(right) + 1)):
                        target = left[i:] + right[:j]
                        count = sum(
                            train[p : p + len(target)] == target
                            for train in rows
                            for p in range(len(train))
                        )
                        if count:
                            expected.append((len(target), count))
            self.assertCountEqual(scores["flat"], expected)
        self.assertCountEqual(
            assignment(index, rows, slots, swap=True)[0]["words"],
            assignment(index, rows, slots, swap=False)[0]["words"],
        )
