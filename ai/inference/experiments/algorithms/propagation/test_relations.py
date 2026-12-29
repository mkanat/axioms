"""Check weak/strict reachability against every order on four vertices."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]
from __future__ import annotations

from itertools import combinations, product
from random import Random
from unittest import TestCase

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.propagation.relations import Relations


class RelationTests(TestCase):
    """Use exact order enumeration and independent Euclidean witnesses."""

    def test_exhaustive(self) -> None:
        """Each unordered pair has no constraint or one of <, <=, =, >=, >."""
        vertices = ((0, 1), (0, 2), (1, 3), (2, 3))
        edges = list(combinations(range(4), 2))
        ranks = list(product(range(4), repeat=4))
        # Each bit denotes one assignment. Four ranks suffice for all weak orders.
        signs: list[dict[int, int]] = []
        options = []
        for i, j in edges:
            masks = {-1: 0, 0: 0, 1: 0}
            for k, values in enumerate(ranks):
                a, b = values[i], values[j]
                masks[(a > b) - (a < b)] |= 1 << k
            signs.append(masks)
            less, tie, more = masks[-1], masks[0], masks[1]
            options.append((less | tie | more, less, less | tie, tie, tie | more, more))
        count = 0
        for selection in product(range(6), repeat=len(edges)):
            possible = (1 << len(ranks)) - 1
            for row, pick in zip(options, selection, strict=True):
                possible &= row[pick]
            if not possible:
                continue
            count += 1
            graph = Relations()
            for (i, j), pick in zip(edges, selection, strict=True):
                if pick in {1, 2, 3}:
                    graph.add(vertices[i], vertices[j], strict=pick == 1)
                if pick in {3, 4, 5}:
                    graph.add(vertices[j], vertices[i], strict=pick == 5)
            for (i, j), masks in zip(edges, signs, strict=True):
                expected = {v for v, mask in masks.items() if mask & possible}
                self.assertEqual(graph.allowed(vertices[i], vertices[j]), expected)
        self.assertEqual(count, 22_488)

    def test_update(self) -> None:
        """An upgraded edge must invalidate previously weak results upstream."""
        graph = Relations()
        self.assertTrue(graph.weak(1, 0, 2))
        self.assertTrue(graph.weak(2, 1, 3))
        self.assertEqual(graph.allowed((0, 1), (3, 2)), {-1, 0})
        self.assertFalse(graph.add((1, 0), (2, 3), strict=False))
        self.assertTrue(graph.decision(2, 1, 3, -1))
        self.assertEqual(graph.allowed((3, 2), (0, 1)), {1})
        self.assertFalse(graph.add((0, 1), (3, 2), strict=True))
        self.assertEqual(graph.version, 3)

    def test_disjoint(self) -> None:
        """Compare AB with CD via the sandwich question and continue to AC."""
        graph = Relations()
        self.assertTrue(graph.decision((0, 2), (1, 2), (0, 3), 0))
        self.assertEqual(graph.allowed((0, 1), (2, 3)), {0})
        self.assertTrue(graph.decision(2, 3, 0, -1))
        self.assertEqual(graph.comparison(0, 1, 2), {-1})
        self.assertEqual(graph.comparison((0, 2), (3, 0), (2, 1)), {0})

    def test_scaled(self) -> None:
        """AB <= AC/2 forces AB < AC. AB > AC/2 leaves the order unknown."""
        graph = Relations()
        self.assertFalse(graph.decision(0, 1, (0, 2), 1))
        self.assertEqual(graph.comparison(0, 1, 2), {-1, 0, 1})
        graph = Relations()
        self.assertTrue(graph.decision(0, (0, 2), 1, 0))
        self.assertEqual(graph.comparison(0, 1, 2), {-1})
        # The projection discards the original scale. Don't invent a tie.
        self.assertEqual(graph.comparison(0, (0, 2), 1), {-1, 0, 1})
        graph = Relations()
        self.assertTrue(graph.weak(0, 1, (0, 2)))
        self.assertEqual(graph.comparison(0, 1, 2), {-1})
        self.assertEqual(graph.comparison(0, (0, 1), 2), {-1})
        self.assertEqual(graph.comparison(0, 2, (0, 1)), {1})

    def test_witnesses(self) -> None:
        """Every supplied drawing must survive integer expansion and propagation."""
        for seed in range(25):
            rows = cases._random_decisions(Random(seed), list(range(5)), 100)  # ruff: ignore[private-member-access]
            graph = Relations()
            for fact in rows:
                graph.decision(*fact)
            for p, x, y, sign in rows:
                self.assertIn(sign, graph.comparison(p, x, y))
                self.assertIn(-sign, graph.comparison(p, y, x))

    def test_disabled(self) -> None:
        """The ablation supplies no shortcuts, even on disjoint inputs."""
        graph = Relations(enabled=False)
        self.assertFalse(graph.decision((0, 2), (1, 2), (0, 3), 0))
        self.assertFalse(graph.weak(0, 1, 2))
        self.assertEqual(graph.allowed((0, 1), (2, 3)), {-1, 0, 1})
        self.assertEqual(graph.version, 0)
