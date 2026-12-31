"""Literal checks for transfer inventories, breadth and ranked paths."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from itertools import combinations, pairwise, product
from math import prod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .data import Edge, Rows

from .data import MAIN, SOURCE, Text, cuts, divide
from .joins import Grid, Top, inherit, propose, triples
from .matrix import Matrix
from .walks import Walks
from .write import construct, render


class TestJoins(unittest.TestCase):
    """Compare optimized paths to explicit use of the paper's origins."""

    def test_heap(self) -> None:
        """A better cut can improve a score without taking a second place."""
        top = Top(3)
        all_scores: Counter[str] = Counter()
        for n in range(200):
            key = str(n**2 % 23)
            score = n % 9 + 1
            top.add(score, key)
            all_scores[key] = max(score, all_scores[key])
            self.assertEqual(
                top.ranked(),
                sorted(((s, k) for k, s in all_scores.items()), reverse=True)[:3],
            )

    def test_corners(self) -> None:
        """Evaluate every possible missing join on all three-by-three grids."""
        cells = list(product("abc", "xyz"))
        for n in range(10):
            for facts in combinations(cells, n):
                grid = Grid(Counter(facts))
                for x in grid.next:
                    counts = grid.counts(x)
                    for y in "xyz":
                        if (x, y) not in facts:
                            witnesses = [
                                (a, b)
                                for a, b in facts
                                if (x, b) in facts and (a, y) in facts
                            ]
                            self.assertEqual(counts[y], len(witnesses))
                            self.assertEqual(grid.witness(x, y), witnesses)

    def test_spellings(self) -> None:
        """One form can appear at different cuts, and a long code is one Mass."""
        self.assertEqual(list(cuts("o@123;d")), [("o", "@123;d"), ("o@123;", "d")])
        text = Text(
            [
                (w,)
                for w in (
                    "ab",
                    "ac",
                    "db",
                    "dc",
                    "de",
                    "fb",
                    "fe",
                    "abz",
                    "fbz",
                    "ffz",
                    "adc",
                    "xaa",
                    "ax",
                    "xa",
                )
            ]
        )
        grid = Grid(text.forms)
        expected: Counter[str] = Counter()
        for x, y in product(grid.next, grid.prev):
            if x + y in text.words or min(len(grid.next[x]), len(grid.prev[y])) < 2:
                continue
            n = len(grid.witness(x, y))
            if n:
                expected[x + y] = max(expected[x + y], n)
        for k in (1, 3, 50):
            result = propose(text, grid, spelling=True, limit=k)
            self.assertEqual(
                result["exchange"],
                sorted(((n, w) for w, n in expected.items()), reverse=True)[:k],
            )
            self.assertTrue(
                all(
                    text.fits_word(w) and text.fits_triples(w)
                    for _, w in result["strict"]
                )
            )

    def test_inherit(self) -> None:
        """Both parts contribute a separate placement to a proposed word."""
        text = Text([("ab", "z"), ("ac", "y"), ("db", "y"), ("de", "z"), ("fe", "y")])
        grid = Grid(text.forms)
        strength = len(grid.witness("a", "e"))
        self.assertEqual(strength, 1)
        outcomes = inherit(text, grid, Grid(text.pairs), [(strength, "ae")])
        self.assertEqual({w for _, w in outcomes["witnesses"]}, {"ae y", "ae z"})
        self.assertNotIn("ae", text.words)

    def test_depth(self) -> None:
        """Joins use the common word once and keep proposed edges distinct."""
        text = Text([("x", "a", "v"), ("x", "u", "b"), ("b", "c")])
        out = triples(text, [(4, "a b"), (5, "c x")])
        self.assertIn((4, "x a b"), out["1-outer"])
        self.assertIn((5, "b c x"), out["1-overlap"])
        self.assertNotIn((5, "b c x"), out["1-outer"])
        self.assertNotIn(("a", "b"), text.pairs)
        self.assertNotIn("x a v", {w for ranked in out.values() for _, w in ranked})

    def test_recursive_matrix(self) -> None:
        """Each step is the complete set at that edit distance from training."""
        original: Rows = [
            tuple(w) for w in ("aaa", "abb", "bba", "bab", "abb", "bbc", "ccc", "aca")
        ]
        matrix = Matrix(original)
        possible = {w for w in product("abc", repeat=3) if matrix.accepts(w)}
        self.assertTrue(possible - set(original))
        visited = set(original)
        parents = set(original)
        for layer in matrix.layers(3):
            expected = Counter(
                w
                for w in possible - visited
                for row in parents
                if sum(a != b for a, b in zip(w, row, strict=True)) == 1
            )
            self.assertEqual(layer, expected)
            parents = set(layer)
            visited.update(layer)

    def test_walks(self) -> None:
        """Brute force the exact ranking, including repeated words and ties."""
        text = Text(
            [tuple(s) for s in ("abca", "acaa", "abca", "abcc", "bcbb", "caba", "cccc")]
        )
        new: set[Edge] = {("b", "a"), ("b", "x"), ("x", "a")} - text.pairs.keys()
        empty: set[Edge] = set()
        for links, required in (
            (empty, empty),
            (new, empty),
            (new, {("x", "a")}),
            (new, new),
        ):
            graph = Walks(text, links, required)
            for placed in (True, False):
                paths = [
                    p
                    for p in product("abcx", repeat=4)
                    if graph.accepts(p, placed=placed)
                ]
                self.assertEqual(graph.sizes(placed=placed), {4: len(paths)})
            scored = []
            for p in paths:
                edges = list(pairwise(p))
                if p in text.rows or (required and required.isdisjoint(edges)):
                    continue
                score = (
                    text.begins[p[0]]
                    * text.ends[p[-1]]
                    * prod(text.pairs.get(e, 1) for e in edges)
                )
                scored.append((score, " ".join(p)))
            self.assertEqual(
                graph.ranked(), sorted(scored, key=lambda t: (-t[0], t[1]))
            )

    def test_permutation(self) -> None:
        """Training row order cannot alter the assembled text lists."""
        rows: Rows = [
            tuple(x) for x in ("abc", "aca", "abb", "baa", "bca", "cab", "ccb", "bac")
        ]
        self.assertEqual(render(construct(rows)), render(construct(rows[::-1])))

    @unittest.skipUnless(SOURCE.is_file(), "Optional local copy of ZL3b")
    def test_groups(self) -> None:
        """Every locus is held out once. Keep all panels of each folio together."""
        seen: set[str] = set()
        for panel in MAIN:
            train, test = divide(SOURCE, panel)
            self.assertTrue({r.folio for r in train}.isdisjoint(r.folio for r in test))
            self.assertTrue(seen.isdisjoint(r.name for r in test))
            seen.update(r.name for r in test)
        self.assertEqual(len(seen), 4130)
