"""Check substitution certificates, fallback and original distinctness."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import product
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.triangle import Triangle
from ai.inference.experiments.algorithms.propagation.substitution import (
    Street,
    Substitution,
    street,
)

A, B, C, D, E = range(5)
M = (A, C)
MIDPOINT = (B, M, (B, M), 0)


class SubstitutionTests(TestCase):
    """Test nested applications and when a solver must retain the original record."""

    def test_street(self) -> None:
        """Both encodings and a two-midpoint chain permit a local deduction."""
        for seed, mode in product(range(24), ("street", "two", "nested")):
            case = street(seed, mode)
            model = Street(case.facts, substitute=True)
            self.assertEqual(model.answer(*case.questions[0]), case.reference[0])
            self.assertTrue(model.hit)

    def test_roles(self) -> None:
        """Apply the same substitution to subjects, alternatives and nested positions."""
        sub = Substitution([MIDPOINT, (D, (B, E), A, 1), (B, D, E, -1)])
        self.assertTrue(sub.safe)
        self.assertEqual(sub.facts, [(D, (M, E), A, 1), (M, D, E, -1)])
        self.assertEqual(sub.rewrite((B, (C, A))), M)
        self.assertEqual(sub.rewrite(((B, D), ((A, D), (C, D)))), (M, D))

    def test_cycle(self) -> None:
        """Two consecutive midpoint identities must leave a finite representation."""
        sub = Substitution([MIDPOINT, (C, (B, D), (C, (B, D)), 0)])
        self.assertTrue(sub.safe)
        self.assertEqual(sub.rewrite(B), M)
        self.assertEqual(sub.rewrite(C), C)
        self.assertTrue(sub.facts)

    def test_fallback(self) -> None:
        """An unproved substitution or an inconclusive rewrite leaves the query open."""
        for mode in ("miss", "open"):
            case = street(2, mode)
            model = Street(case.facts, substitute=True)
            self.assertEqual(model.answer(*case.questions[0]), case.reference[0])
            self.assertFalse(model.hit)
        self.assertFalse(Substitution([(A, B, M, 0)]).changed)

    def test_guard(self) -> None:
        """The rewritten premise with a repeated participant must not enter inference."""
        sub = Substitution([MIDPOINT, (B, M, D, -1)])
        self.assertFalse(sub.safe)
        self.assertFalse(sub.facts)

    def test_distinct(self) -> None:
        """B is at M, so D cannot also be there. Deleting B would permit a tie."""
        self.assertEqual(Triangle([]).answer(D, M, (D, M)), {0, 1})
        self.assertEqual(Street([MIDPOINT], substitute=True).answer(D, M, (D, B)), {1})
