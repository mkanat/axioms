"""Audit sharing, coordinate rules, exposure depth and witness counts."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from ai.training.allpairs.recursive.matrix import Cell, Pool
from ai.training.allpairs.recursive.run import Census, Count, bracketings


class MatrixTests(unittest.TestCase):
    """Check recursive views against direct positions."""

    def test_sharing(self) -> None:
        """Keep occurrence identity through translation and reuse."""
        pool = Pool()
        a, b, c, d = (pool.atom(0, i, "x") for i in (0, 1, 5, 6))
        first, second = pool.join(a, b), pool.join(c, d)
        self.assertIs(first.node, second.node)
        self.assertNotEqual(first, second)
        self.assertIsNot(first.node, pool.join(a, c).node)
        self.assertEqual(
            list(pool.join(first, second).leaves()), [(i, "x") for i in (0, 1, 5, 6)]
        )
        other = pool.atom(1, 9, "x")
        with self.assertRaises(ValueError):
            pool.join(a, other)
        with self.assertRaises(ValueError):
            Cell(a, other)
        with self.assertRaises(ValueError):
            pool.join(first, b)

    def test_block(self) -> None:
        """Compare all subblocks of mixed-depth placements with their transposes."""
        pool = Pool()
        atoms = tuple(pool.atom(0, i, "a") for i in (0, 1, 4, 9, 12))
        for root in bracketings(pool, atoms):
            stack = [Cell(root, root)]
            seen: set[tuple[int, int]] = set()
            while stack:
                cell = stack.pop()
                t, o = cell.target, cell.origin
                reverse = Cell(o, t)
                rows, cols = cell.shape
                self.assertEqual(reverse.shape, (cols, rows))
                if not rows:
                    seen.add((t.start, o.start))
                    self.assertEqual(cell.distance, t.start - o.start)
                    with self.assertRaises(IndexError):
                        cell[(0, 0)]
                    continue
                total = Fraction(0)
                for i, j in product(range(rows), range(cols)):
                    child = cell[(i, j)]
                    self.assertEqual(child.distance, -reverse[(j, i)].distance)
                    self.assertEqual(
                        child.distance,
                        cell.distance
                        + (child.target.center - t.center)
                        - (child.origin.center - o.center),
                    )
                    total += child.distance
                    stack.append(child)
                self.assertEqual(total, rows * cols * cell.distance)
            self.assertEqual(
                seen, {(a.start, b.start) for a, b in product(atoms, repeat=2)}
            )

    def test_last_level(self) -> None:
        """Force the first difference at any chosen power-of-two width."""
        pool = Pool()
        for depth in range(2, 10):
            width = 2**depth
            views: list[list[tuple[Fraction, ...]]] = []
            for row in range(2):
                items = [
                    pool.atom(
                        row, 4 * i + (row if i == 0 else -row if i == 1 else 0), "a"
                    )
                    for i in range(width)
                ]
                while len(items) > 2:
                    items = [
                        pool.join(items[i], items[i + 1])
                        for i in range(0, len(items), 2)
                    ]
                views.append(list(Cell(*items).layers()))
            self.assertEqual(len(views[0]), depth)
            self.assertEqual(views[0][:-1], views[1][:-1])
            self.assertNotEqual(views[0][-1], views[1][-1])

    def test_flat_equivalence(self) -> None:
        """Recover every four-anchor geometry from the last frontier."""
        pool = Pool()
        for positions in combinations(range(10), 4):
            a, b, c, d = (pool.atom(0, i, "x") for i in positions)
            view = Cell(pool.join(a, b), pool.join(c, d))
            ac, bc, ad = list(view.layers())[-1]
            self.assertEqual(view[(1, 1)].distance, bc + ad - ac)
            self.assertEqual(
                (0, bc - ac, -ac, -ad), tuple(i - positions[0] for i in positions)
            )

    def test_deep(self) -> None:
        """Read a single path beyond Python's usual call depth."""
        pool = Pool()
        first = pool.atom(0, 0, "a")
        last = pool.atom(0, 1, "a")
        depth = 2048
        root = first
        for i in range(1, depth + 1):
            last = pool.atom(0, i, "a")
            root = pool.join(root, last)
        self.assertEqual(root.center, depth - 1 + Fraction(1, 2**depth))
        self.assertEqual(len(list(root.leaves())), depth + 1)
        cell = Cell(root, last)
        for _ in range(depth):
            self.assertEqual(cell.shape, (2, 1))
            cell = cell[(0, 0)]
        self.assertEqual(cell.distance, -depth)
        self.assertEqual(cell.shape, (0, 0))

    def test_count(self) -> None:
        """Exclude within-sentence coincidences while retaining multiplicity."""
        stats = Census()
        stats.add(Counter({"a": 3, "b": 5}))
        self.assertEqual(stats.result(), Count(0, 0))
        stats.add(Counter({"a": 2}))
        self.assertEqual(stats.result(), Count(6, 5))
        stats.add(Counter({"a": 3}))
        self.assertEqual(stats.result(), Count(21, 8))
