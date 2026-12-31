"""Check the fast implementation against a literal forward search."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library unittest.
from __future__ import annotations

import unittest
from itertools import combinations, combinations_with_replacement, product
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.allpairs.saturation.run import compile_search, search

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.allpairs.saturation.run import Rows

type Pair = tuple[str, str]


def pair(x: str, y: str) -> Pair:
    """Order by token instead of C++ encounter ID."""
    return (x, y) if x <= y else (y, x)


def literal(rows: Rows) -> tuple[dict[Pair, int], int]:
    """Try all origin occurrences, distinct rows and signed shifts."""
    vocab = sorted({x for row in rows for x in row})
    distance = dict.fromkeys(combinations(vocab, 2), -1)
    links: dict[Pair, set[Pair]] = {
        p: set() for p in combinations_with_replacement(vocab, 2)
    }
    for left, right in combinations(rows, 2):
        for i, j in product(range(len(left)), range(len(right))):
            source = pair(left[i], right[j])
            for shift in range(-min(i, j), min(len(left) - i, len(right) - j)):
                goal = pair(left[i + shift], right[j + shift])
                if goal != source:
                    links[source].add(goal)
    frontier = {(x, x) for x in vocab}
    depth = 0
    while frontier:
        depth += 1
        frontier = {q for p in frontier for q in links[p] if distance.get(q) == -1}
        for q in frontier:
            distance[q] = depth
    return distance, sum(bool(links[q]) for q in distance)


class SearchTest(unittest.TestCase):
    """Compare every pair's distance including unreached pairs."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile a private binary."""
        folder = cls.enterClassContext(TemporaryDirectory())
        cls.binary = compile_search(folder)

    binary: ClassVar[Path]

    def compare(self, rows: Rows) -> None:
        """Compare independent enumerations."""
        expected, possible = literal(rows)
        result = search(self.binary, rows, "--dump")
        actual: dict[Pair, int] = {}
        for line in result.splitlines():
            fields = line.split()
            if fields[0] == "pair":
                _, x, y, k = fields
                actual[pair(x, y)] = int(k)
        self.assertEqual(actual, expected)
        self.assertIn(f"productive {possible}\n", result)

    def test_repeats(self) -> None:
        """Exhaust all four-row multisets of pairs on three tokens."""
        for entries in combinations_with_replacement(product("abc", repeat=2), 4):
            self.compare([list(row) for row in entries])

    def test_offsets(self) -> None:
        """Check different widths, singleton rows, same-row repeats and shifts."""
        for corpus in (
            "a xaxb",
            "a bc c defb bxa",
            "xayxb xc cdd dx d",
            "abacde bdabx fzbyx zagy a b",
        ):
            self.compare([list(row) for row in corpus.split()])

    def test_blocks(self) -> None:
        """Exercise sparse and dense paths spanning multiple machine words."""
        rows = [["x", str(i), "x", str(i + 1)] for i in range(0, 135, 2)]
        rows.extend([["x", "0", "y"], ["y", "1", "x"]])
        self.compare(rows)

    def test_trace(self) -> None:
        """Check a three-step chain reopened at new uses."""
        rows = [list(row) for row in ["xa", "xb", "ac", "bd", "ec", "fd"]]
        self.compare(rows)
        result = search(self.binary, rows, "e", "f")
        self.assertIn("depth 3 e f", result)
