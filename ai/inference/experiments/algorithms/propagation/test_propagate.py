"""Check sign propagation against direct arithmetic and independent linear solving."""

# ruff: file-ignore[pytest-unittest-assertion, private-member-access]
from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation import propagate
from ai.inference.experiments.algorithms.propagation.propagate import Propagation, legal
from ai.inference.experiments.algorithms.propagation.relations import Relations

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query


def _sign(value: int) -> int:
    return int(value > 0) - int(value < 0)


class PropagationTests(TestCase):
    """Cover all weak and strict cases, feedback, legal questions and reuse."""

    def test_sign_table(self) -> None:
        """Enumerate all 216 domain triples with exact integer sums.

        Magnitudes 1 and 2 witness both orders and equality for opposite preferences.
        """
        for domains, allowed in propagate._TABLE.items():
            witnesses = set()
            for a, b in product(range(-2, 3), repeat=2):
                signs = _sign(a + b), _sign(a), _sign(b)
                if all(v in options for v, options in zip(signs, domains, strict=True)):
                    witnesses.add(signs)
            for i, values in enumerate(allowed):
                self.assertEqual(values, {row[i] for row in witnesses})

    def test_legal(self) -> None:
        """Regrouping and reversal do not create distinct participants."""
        first = (0, (1, 2))
        second = ((1, 0), (2, 0))
        self.assertFalse(legal(first, second, 3))
        self.assertFalse(legal((first, second), 4, 5))
        self.assertFalse(legal((0, 1), 1, 0))
        self.assertTrue(legal(first, 1, 0))
        self.assertTrue(legal((0, 1), 0, 2))
        self.assertEqual(propagate.propagate([], ((0, 1), 0, 2), Relations()), [])

    def test_collections(self) -> None:
        """Compare every forward and reverse result with Linear on nested alternatives."""
        x = (0, (1, 2))
        y = (3, (4, 5))
        for a, b in product((-1, 0, 1), repeat=2):
            for p, q in [(6, (6, 7)), ((6, 7), 6)]:
                facts: list[Decision] = [(p, x, y, a), (7, y, x, b)]
                target: Query = q, y, ((0, 1), (2, 0))
                answers = propagate.propagate(facts, target, Relations())
                expected = Linear(facts).answer(*target)
                if len(expected) == 1:
                    self.assertIn((*target, next(iter(expected))), answers)
                else:
                    self.assertEqual(answers, [])

    def test_shared_member(self) -> None:
        """Overlapping alternatives can still supply three distinct representatives."""
        facts: list[Decision] = [((0, 3), 1, (0, 2), 0), (3, 1, (0, 2), 0)]
        self.assertIn(
            (0, 1, (0, 2), 0), propagate.propagate(facts, (0, 1, (0, 2)), Relations())
        )

    def test_weak(self) -> None:
        """Weak member plus strict member gives strict. Two weak members need more evidence."""
        graph = Relations()
        graph.weak(0, 2, 3)
        graph.weak(1, 2, 3)
        index = Propagation([], graph)
        q: Query = ((0, 1), 2, 3)
        self.assertEqual(index.infer(q), [])
        graph.decision(1, 2, 3, -1)
        self.assertIn((*q, -1), index.infer(q))
        self.assertIn(((0, 1), 3, 2, 1), index.infer(((0, 1), 3, 2)))

    def test_reverse_weak(self) -> None:
        """A tie reverses a weak comparison and can complete another strict path."""
        graph = Relations()
        graph.weak(0, 2, 3)
        graph.decision(1, 2, 4, -1)
        facts: list[Decision] = [((0, 1), 2, 3, 0)]
        self.assertIn((1, 3, 4, -1), propagate.propagate(facts, (1, 3, 4), graph))
        self.assertEqual(graph.comparison(1, 2, 3), {0, 1})

    def test_feedback(self) -> None:
        """The first pair is solved on the second pass by revisiting earlier rules."""
        facts: list[Decision] = [((0, 1), 4, 5, 0), ((1, 2), 4, 5, 0), (2, 4, 5, -1)]
        q: Query = (0, 5, 4)
        graph = Relations()
        for fact in facts:
            graph.decision(*fact)
        index = Propagation(facts, graph)
        self.assertNotIn((*q, 1), index.infer(q, repeat=False))
        self.assertIn((*q, 1), index.infer(q))

    def test_cycle(self) -> None:
        """Local propagation can miss a forced cycle. Leave it for the exact fallback."""
        facts: list[Decision] = [
            ((0, 1), 3, 4, 0),
            ((1, 2), 3, 4, 0),
            ((2, 0), 3, 4, 0),
        ]
        q: Query = (0, 3, 4)
        self.assertEqual(propagate.propagate(facts, q, Relations()), [])
        self.assertEqual(Linear(facts).answer(*q), {0})
