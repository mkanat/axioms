"""Check the residual argument independently against literal small tables."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from typing import TYPE_CHECKING

from .finish import LEFT, RELATIVE, RIGHT, candidates, solve, tables
from .invert import observe
from .residual import finish
from .solutions import equations, solutions

if TYPE_CHECKING:
    from .finish import Fact
    from .invert import Row
    from .solutions import Equation


def direct(rows: tuple[Row, ...], k: int) -> Counter[Fact]:
    """Measure all three coordinate systems on the original rows."""
    facts: Counter[Fact] = Counter()
    for row in rows:
        for h in range(1, k + 1):
            for key in combinations(enumerate(row), h):
                facts[(RELATIVE, tuple((p - key[0][0], w) for p, w in key))] += 1
                if h < k:
                    facts[(LEFT, key)] += 1
                    facts[
                        (RIGHT, tuple((len(row) - 1 - i, w) for i, w in reversed(key)))
                    ] += 1
                if h < k - 1:
                    facts[(len(row), key)] += 1
    return facts


class Resolution(unittest.TestCase):
    """A candidate is a possible row until incompatible counts rule it out."""

    def test_coordinates(self) -> None:
        """Read both edges and the exact length from translated counts."""
        rows = tuple(x for n in range(1, 6) for x in product((1, 2), repeat=n))
        for layer in (rows, ((2, 1, 1), (2, 1, 1), (2,), (1, 2, 2, 2, 3))):
            for k in range(3, 6):
                self.assertEqual(tables(observe(layer, k), k), direct(layer, k))

    def test_possible(self) -> None:
        """Exhaust literal supports and compare with the candidate generator."""
        alphabet = tuple(x for n in (1, 2, 3) for x in product((1, 2), repeat=n))
        demands = {row: set(direct((row,), 3)) for row in alphabet}
        for rows in combinations_with_replacement(alphabet, 3):
            data = tables(observe(rows, 3), 3)
            pool = list(candidates(data, 3, absolute=False))
            self.assertEqual(
                set(pool), {x for x in alphabet if demands[x] <= data.keys()}
            )
            self.assertEqual(len(pool), len(set(pool)))
            found, unresolved, _ = solve(data, 3, absolute=False)
            self.assertTrue(found <= Counter(rows))
            self.assertTrue((Counter(rows) - found).keys() <= set(unresolved))
            matrix = equations(pool, observe(rows, 3), 3)
            self.assertEqual(
                list(solutions(matrix, len(pool))), [tuple(rows.count(x) for x in pool)]
            )

    def test_ambiguity(self) -> None:
        """The two shortest triple collisions are distinguished by absolute triples."""
        a: list[Row] = [(1, 1, 1, 2), (1, 2, 2, 2), (2, 1, 2, 1), (2, 2, 1, 1)]
        b: list[Row] = [(1, 1, 2, 2), (1, 2, 1, 2), (2, 1, 1, 1), (2, 2, 2, 1)]
        self.assertEqual(observe(a, 3), observe(b, 3))
        for bag in [Counter(a), Counter(b)]:
            left, pool, _ = finish(bag, 3, absolute=False)
            self.assertEqual(left, bag)
            expected = {tuple(rows.count(r) for r in pool) for rows in (a, b)}
            self.assertEqual(
                set(solutions(equations(pool, observe(a, 3), 3), len(pool))), expected
            )
            self.assertFalse(finish(left, 3, absolute=True)[0])

    def test_integer_solutions(self) -> None:
        """Validate the divisibility and nonnegativity tests by exhaustive search."""
        for first, second in product(range(6), repeat=2):
            system: list[Equation] = [
                (((0, 2), (1, 1), (2, 3)), first),
                (((1, 2), (2, 1), (3, 1)), second),
            ]
            possible = {
                x
                for x in product(range(6), repeat=4)
                if 2 * x[0] + x[1] + 3 * x[2] == first
                and 2 * x[1] + x[2] + x[3] == second
            }
            self.assertEqual(set(solutions(system, 4)), possible)
