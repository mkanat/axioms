"""Cross-check the graph selector's fast paths and domain boundaries."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import permutations, product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.selection.graph import Graph

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query


class GraphTests(TestCase):
    """The batch size and index affect cost but must preserve the answer sets."""

    def test_indexes(self) -> None:
        """Check both switching points on dense and sparse records."""
        dense: list[Decision] = [(0, 1, 2, -1), (2, 0, 3, -1)]
        sparse: list[Decision] = [(i, i + 1, i + 2, -1) for i in range(0, 36, 3)]
        self.assertFalse(Graph(dense, 5).closure)
        self.assertTrue(Graph(dense, 6).closure)
        self.assertFalse(Graph(sparse, 511).closure)
        self.assertTrue(Graph(sparse, 512).closure)
        with self.assertRaisesRegex(ValueError, "Unknown graph index"):
            Graph([], 5, "other")

    def test_reordered_pairs(self) -> None:
        """Check member permutations, reversed alternatives, ties and open answers."""
        facts: list[Decision] = [(0, 1, 2, -1), (1, 0, 3, 0), (2, 0, 3, -1)]
        graph = [Graph(facts, 8, mode) for mode in ("auto", "search", "closure")]
        reference = Linear(facts)
        for a, b, c, d in permutations(range(4)):
            queries: list[Query] = [
                (a, b, c),
                ((a, b), c, d),
                (((a, b), c), ((b, a), a), ((a, b), d)),
                (a, (b, c), (b, d)),
            ]
            queries.extend(
                product(((a, c), (c, a)), ((b, c), (c, b)), ((d, a), (a, d)))
            )
            for q in queries:
                expected = reference.answer(*q)
                for model in graph:
                    self.assertEqual(model.answer(*q), expected, q)

    def test_overlap(self) -> None:
        """Never apply two-member matching to an overlapping alternative."""
        for mode in ("auto", "search", "closure"):
            model = Graph([], 1, mode)
            self.assertIsNone(model.answer((0, 1), 0, 2))
            self.assertIsNone(model.answer(0, 1, (0, 2)))
            self.assertIsNone(model.answer((0, 1), (0, 2), (2, 3)))
            self.assertEqual(model.answer(0, 1, 1), {0})
            self.assertEqual(model.answer(0, ((1, 2), 3), (3, (2, 1))), {0})
            # Both comparisons cancel to individual distances.
            self.assertEqual(model.answer((0, 1), (0, 2), (1, 2)), {-1, 0, 1})
            self.assertEqual(model.answer((0, 1), (0, 2), (2, 0)), {0})

    def test_deep_nesting(self) -> None:
        """Avoid recursion in the general graph test."""

        def nest(member: Point) -> Point:
            return 0, member

        subject: Point = 1
        for _ in range(1200):
            subject = nest(subject)
        model = Graph([(0, 2, 3, 0), (1, 2, 3, -1)], 60)
        self.assertEqual(model.answer(subject, 2, 3), {-1})
