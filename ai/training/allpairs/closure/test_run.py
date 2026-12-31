"""Compare the clique implementation to literal synchronized shifts."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library unittest.
from __future__ import annotations

import unittest
from itertools import combinations, combinations_with_replacement, product
from typing import TYPE_CHECKING

from ai.training.allpairs.closure.provenance import Step, proof, supports
from ai.training.allpairs.closure.run import confirmed, fresh, groups, layers, pair

if TYPE_CHECKING:
    from ai.training.allpairs.closure.run import Pair, Rows


def shifts(left: tuple[str, ...], right: tuple[str, ...], origin: Pair) -> set[Pair]:
    """Shift every pair of origins within the two rows."""
    targets: set[Pair] = set()
    for a, x in enumerate(left):
        for b, y in enumerate(right):
            if pair(x, y) == origin:
                targets.update(
                    pair(left[a + d], right[b + d])
                    for d in range(-min(a, b), min(len(left) - a, len(right) - b))
                )
    return targets - {origin}


def explicit(rows: Rows, *, reuse: bool) -> set[Pair]:
    """Visit actual occurrence pairs, tracking available rows with every fact."""
    agenda = [((x, x), frozenset(range(len(rows)))) for row in rows for x in row]
    seen = set(agenda)
    while agenda:
        origin, available = agenda.pop()
        for i, j in combinations(available, 2):
            for target in shifts(rows[i], rows[j], origin):
                state = target, (available if reuse else available - {i, j})
                if state not in seen:
                    seen.add(state)
                    agenda.append(state)
    return {p for p, _ in seen}


class ClosureTest(unittest.TestCase):
    """Check all short inputs, distinct repeated uses, cycles and new pairs."""

    def test_exhaustive(self) -> None:
        """Every four-row multiset of two-symbol strings on three Masses."""
        for rows in combinations_with_replacement(product("abc", repeat=2), 4):
            seeds: set[Pair] = {(x, x) for row in rows for x in row}
            index = groups(rows)
            self.assertEqual(
                seeds.union(*layers(seeds, index)), explicit(rows, reuse=True)
            )
            self.assertEqual(fresh(seeds, index, 4)[-1], explicit(rows, reuse=False))

    def test_new(self) -> None:
        """A true two-step extension with separate witnesses and reverse edges."""
        rows = tuple(map(tuple, ("xa", "xb", "ac", "bd")))
        seeds: set[Pair] = {(x, x) for row in rows for x in row}
        index = groups(rows)
        self.assertEqual(list(layers(seeds, index)), [{("a", "b")}, {("c", "d")}])
        self.assertIn(("a", "b"), next(layers({("c", "d")}, index)))
        table = fresh(seeds, index, 4)
        self.assertIn(("c", "d"), table[-1])
        self.assertTrue(all(("c", "d") not in pool for pool in table[:-1]))

    def test_alternatives(self) -> None:
        """Only the second proof of (a,b) leaves both required sentences free."""
        rows = tuple(map(tuple, ("xac", "xb", "ya", "yb", "bd")))
        seeds: set[Pair] = {(x, x) for row in rows for x in row}
        table = fresh(seeds, groups(rows), len(rows))
        self.assertEqual(list(supports(table, ("a", "b"))), [3, 12])
        self.assertEqual(list(supports(table, ("c", "d"))), [29])
        self.assertEqual(
            proof(rows, table, ("c", "d"), 29),
            [Step(2, 0, 3, 0, 1), Step(0, 1, 4, 0, 1)],
        )

    def test_same(self) -> None:
        """A repeated Mass in one sentence cannot count as distinct rows."""
        rows = (tuple("xaxb"),)
        seeds: set[Pair] = {(x, x) for x in rows[0]}
        self.assertFalse(list(layers(seeds, groups(rows))))
        self.assertIn(("a", "b"), next(layers(seeds, groups(rows, same_row=True))))
        contexts = {"a": {("x", "x"): {1}}, "b": {("x", "x"): {1}}}
        self.assertFalse(confirmed(("a", "b"), contexts))
        contexts["a"][("x", "x")].add(2)
        self.assertTrue(confirmed(("a", "b"), contexts))
