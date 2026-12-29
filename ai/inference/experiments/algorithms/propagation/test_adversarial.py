"""Small counterexamples to strengthening any one shortcut without checking geometry."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Euclidean
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.propagate import legal, propagate
from ai.inference.experiments.algorithms.propagation.relations import Relations
from ai.inference.experiments.algorithms.propagation.substitution import Substitution

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query

A, B, C, D = range(4)
M = (A, C)
MIDPOINT = (B, M, (B, M), 0)


class AdversarialTests(TestCase):
    """Preserve distinctness and all uncertainty after combining the rules."""

    def check(self, facts: list[Decision], q: Query, expected: set[int]) -> None:
        """Compare both orientations with the original coordinate formulation."""
        self.assertTrue(legal(*q))
        self.assertTrue(all(legal(p, x, y) for p, x, y, _ in facts))
        p, x, y = q
        for model in (Euclidean(facts), Integrated(facts, timeout_ms=1000)):
            self.assertEqual(model.answer(p, x, y), expected)
            self.assertEqual(model.answer(p, y, x), {-v for v in expected})

    def test_distinctness_survives_substitution(self) -> None:
        """B=M prohibits D=M even when B never occurs in the question."""
        q = D, M, (D, M)
        self.check([], q, {0, 1})
        self.check([MIDPOINT], q, {1})

    def test_nested_coincidence(self) -> None:
        """Two legal alternatives can become the same participant after rewriting."""
        sub = Substitution([MIDPOINT])
        q = D, (B, A), (M, A)
        self.assertFalse(sub.valid(*(sub.rewrite(t) for t in q)))
        self.check([MIDPOINT], q, {0})
        self.check([MIDPOINT], (B, A, C), {0})

    def test_equal_radius_is_insufficient(self) -> None:
        """AB=AC/2 permits either B=M or a different point on the same sphere."""
        facts: list[Decision] = [(A, B, M, 0)]
        self.assertEqual(Substitution(facts).rewrite(B), B)
        self.check(facts, (B, A, C), {-1, 0})

    def test_participation_after_regrouping(self) -> None:
        """Apply the Space paper's equal-contribution rule to nested members too."""
        first, second = (C, (A, B)), ((C, A), (C, B))
        for valid in (legal, Substitution.valid):
            self.assertTrue(valid(A, (A, B), C))
            self.assertFalse(valid((A, B), A, B))
            self.assertFalse(valid((A, B), (B, A), C))
            self.assertFalse(valid(D, first, second))
            self.assertFalse(valid(D, (first, second), A))

    def test_agreement_only_combines_subjects(self) -> None:
        """A at zero prefers B=1 to C=-2 and to each of D=2,4,6."""
        self.check([(A, B, C, -1), (A, B, D, -1)], (A, B, (C, D)), {-1, 0, 1})

    def test_reverse_agreement_with_partial_member(self) -> None:
        """A tying pair and a weak member preference allow a tie at the other member."""
        facts: list[Decision] = [(A, B, M, 0), ((B, D), A, C, 0)]
        graph = Relations()
        for fact in facts:
            graph.decision(*fact)
        consequences(facts, graph)
        propagate(facts, (D, A, C), graph)
        self.assertEqual(graph.comparison(D, A, C), {0, 1})
        self.check(facts, (D, A, C), {0, 1})

    def test_weak_chain_with_incompatible_ties(self) -> None:
        """AB ≤ BC ≤ BD, but a tie would make B the midpoint of AC and CD, so A=D."""
        facts: list[Decision] = [(A, B, M, 0), (C, B, (C, D), 0)]
        graph = Relations()
        for fact in facts:
            graph.decision(*fact)
        consequences(facts, graph)
        self.assertEqual(graph.comparison(B, A, D), {-1, 0})
        self.check(facts, (B, A, D), {-1})
