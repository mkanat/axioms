"""Check graph changes and solver reuse across different orders of the same queries."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.selection.batches import generate
from ai.inference.experiments.algorithms.selection.promote import Broader, Promote


class Inspect(Promote):
    """Expose the index type without changing its selection."""

    @property
    def closure(self) -> bool:
        """Indicate whether the active graph is a closure."""
        return self._graph is not None and self._graph.closure


class PromotionTests(TestCase):
    """A switch may depend on question order but inferred answers cannot."""

    def test_irregular(self) -> None:
        """Mix an Entity question, two pairs and nested pairs on one record."""
        for stride in (1, 20):
            case = generate(9123, n=18, count=4, kind="mixed", stride=stride)
            oracle = Linear(case.facts)
            for index in range(4):
                batch = case.questions[index:] + case.questions[:index]
                for method in (Promote, Broader):
                    solver = method(case.facts, len(batch))
                    for q in batch:
                        self.assertEqual(solver.answer(*q), oracle.answer(*q))

    def test_switch(self) -> None:
        """Switch only on a dense record and keep the new index thereafter."""
        for stride in (1, 20):
            case = generate(8723, n=18, count=4, kind="entity", stride=stride)
            solver = Inspect(case.facts, 4)
            solver.answer(0, 1, 2)
            self.assertFalse(solver.closure)
            solver.answer(0, ((1, 2), (3, 4)), ((5, 6), (7, 8)))
            self.assertEqual(solver.closure, stride == 1)
            solver.answer(0, 1, 2)
            self.assertEqual(solver.closure, stride == 1)

    def test_compact(self) -> None:
        """Extend the trigger for two pairs only in the broader variant."""
        self.assertFalse(Promote.wide(0, (1, 2), (3, 4)))
        self.assertTrue(Broader.wide(0, (1, 2), (3, 4)))
        self.assertFalse(Broader.wide(0, (1, 2), (2, 4)))
        self.assertFalse(Broader.wide((0, 1), (2, 1), (0, 3)))
        for method in (Promote, Broader):
            self.assertTrue(method.wide(0, ((1, 2), 3), ((4, 5), 6)))
