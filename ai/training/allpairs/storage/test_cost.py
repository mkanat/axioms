"""Exhaustive fixture for the all-pair witness benchmark."""

# ruff: file-ignore[pytest-unittest-assertion]  # Run with the standard library.

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.allpairs.storage.cost import (
    Explicit,
    histogram,
    inventory,
    join,
    materialize,
    reference,
)
from ai.training.allpairs.storage.sweep import expand, sweep
from ai.training.completion.index import Index, build


class TestStorage(unittest.TestCase):
    """Compare against every occurrence tuple, including identical labels."""

    def test_all_cells(self) -> None:
        """Keep the diagonal, orientation, row identity and duplicate lines."""
        with TemporaryDirectory() as name:
            root = Path(name)
            path = root / "input"
            lines = ["A b a", "", "a", "b a b", "A b a", "C"]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            build(path, root / "index")
            t = Index(root / "index")
            directory = root / "pairs"
            directory.mkdir()
            stats = materialize(t, directory)
            packed = Explicit(directory)
            totals = inventory(t.starts)
            self.assertEqual(totals["rows"], 6)
            self.assertEqual(totals["pairs"], 29)
            self.assertEqual(totals["thirds"], 83)
            self.assertEqual(totals["distinct_triples"], 18)
            self.assertEqual(stats["pairs"], 29)
            self.assertEqual(stats["thirds"], 83)
            self.assertEqual(stats["cells"], 5)
            self.assertEqual(stats["gaps"], 11)
            keys = list(product(range(1, 4), range(1, 4)))
            for (a, b), pairs in reference(t, keys).items():
                self.assertEqual(pairs, packed.query(a, b))
                self.assertEqual(pairs, join(t, a, b))
                expected: Counter[int] = Counter()
                for line in lines:
                    words = t.encode(line.split())
                    for x, y, z in product(words, repeat=3):
                        if (x, y) == (a, b):
                            expected[z] += 1
                for expanded in (True, False):
                    self.assertEqual(expected, histogram(t, a, b, expanded=expanded))
            a, b = t.encode(["a", "b"])
            self.assertEqual(len(packed.query(a, a)), 10)
            self.assertEqual(len(packed.query(a, b)), 6)

    def test_intervals(self) -> None:
        """Include alternating, repeated and overlapping endpoints."""
        for n in range(10):
            for row in product(range(2), repeat=n):
                self.assertEqual(sweep(list(row)), expand(list(row)))
