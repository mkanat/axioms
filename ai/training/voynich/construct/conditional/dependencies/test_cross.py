"""Verify matching, multiplicities and the information lost by pair projections."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from math import prod

from . import cross, swap


class CrossTest(unittest.TestCase):
    """Check the two procedures on minimal witnesses."""

    def test_same_margins(self) -> None:
        """The two full training texts agree everywhere in pair Mobility."""
        cube = ("a", "b", "mom", "mum", "r", "s")
        even, odd = cross.configurations(cube)
        for i, j in combinations(range(3), 2):
            self.assertEqual(
                Counter((t[i], t[j]) for t in even), Counter((t[i], t[j]) for t in odd)
            )
        held = cross.groups({str(i): [row] for i, row in enumerate(even)}, facing=False)
        for train, win in [(even, 1), (odd, 0)]:
            scores, examples = cross.compare(Counter(train), held)
            self.assertEqual(examples[0][:6], cube)
            self.assertEqual(scores["matched"].wins, win)
            self.assertEqual(scores["matched"].losses, 1 - win)
            self.assertEqual(scores["matched"].control2, 1)
            self.assertEqual(scores["positive"].cubes, 0)
        scores, _ = cross.compare(Counter((*even, *odd)), held)
        self.assertEqual(scores["positive"].ties, 1)

    def test_groups(self) -> None:
        """Match brute-force multiplicities and reject reuse of a document."""
        counts = [[0, 1, 2, 1], [4, 1, 3, 0], [1, 0, 0, 3], [2, 1, 1, 5]]
        expected = sum(
            prod(counts[i][j] for i, j in enumerate(p)) for p in permutations(range(4))
        )
        self.assertEqual(cross.across(*counts), expected)
        self.assertEqual(cross.across(*([[1, 0, 0, 0]] * 4)), 0)

    def test_foldout(self) -> None:
        """One foldout supplies at most one witness without moving other folios."""
        names = ("f85", "f86", "fRos", "f20", "f21")
        docs: dict[str, list[tuple[str, ...]]] = {
            name: [(name, "a", "b")] for name in names
        }
        grouped = cross.groups(docs, facing=False)
        for name in names[:3]:
            self.assertEqual(grouped[(name, "a", "b")], grouped[("f85", "a", "b")])
        ordered = sorted(names, key=lambda s: sha256(s.encode()).digest())
        for name in ("f85", "f20", "f21"):
            self.assertEqual(grouped[(name, "a", "b")][ordered.index(name) % 4], 1)

    def test_projection(self) -> None:
        """Keep row boundaries and extended signs."""
        rows: list[tuple[str, ...]] = [("abc", "def"), ("abc@123;", "def", "@987;gh")]
        self.assertEqual(
            list(cross.triples(rows, facing=True)), [("@123;", "def", "@987;")]
        )

    def test_swap(self) -> None:
        """One extra distance-two witness breaks a match."""
        observed = [("a", "m", "r"), ("b", "m", "s")]
        train = Counter([*observed, ("a", "x", "s"), ("b", "x", "r")])
        held = cross.groups({"1": [observed[0]], "2": [observed[1]]}, facing=False)
        self.assertEqual(swap.compare(train, held, cap=False)["positive"].wins, 1)
        train[("a", "x", "s")] += 1
        self.assertEqual(swap.compare(train, held, cap=False)["all"].cubes, 0)
