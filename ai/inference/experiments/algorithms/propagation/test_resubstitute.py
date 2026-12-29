"""Check extra substitution passes, including a control where no alias exists."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Euclidean
from ai.inference.experiments.algorithms.propagation.propagate import legal
from ai.inference.experiments.algorithms.propagation.resubstitute import (
    Expanded,
    Revisit,
    sample,
)
from ai.inference.experiments.algorithms.propagation.substitution import Substitution

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query


class ResubstitutionTests(TestCase):
    """Cover both orientations of each query and labels drawn in several orders."""

    def test_candidates(self) -> None:
        """Direct indexing misses a hidden midpoint, both expansions recover it."""
        for seed in range(12):
            for mode in ("hidden", "direct"):
                case = sample(seed, mode)
                self.assertEqual(Substitution(case.facts).changed, mode == "direct")
                self.assertTrue(all(legal(p, a, b) for p, a, b, _ in case.facts))
                (p, x, y), (value,) = case.questions[0], case.reference[0]
                for method in (Expanded, Revisit):
                    model = method(case.facts)
                    self.assertEqual(model.answer(p, x, y), {value})
                    self.assertEqual(model.answer(p, y, x), {-value})
                    self.assertEqual(model.fallback_calls, 0)

    def test_miss(self) -> None:
        """The newly derived tie in the miss control does not force coincidence."""
        case = sample(19, "miss")
        q = case.questions[0]
        reference = Euclidean(case.facts).answer(*q)
        self.assertEqual(reference, {-1, 0, 1})
        for method in (Expanded, Revisit):
            model = method(case.facts)
            self.assertEqual(model.answer(*q), reference)
            self.assertEqual(model.fallback_calls, 1)

    def test_distinctness(self) -> None:
        """Only the original facts exclude D=M because B and D are distinct."""
        a, b, c, d = range(4)
        m = a, c
        n = b, m
        facts: list[Decision] = [(d, m, n, 0), ((d, b), m, n, 0)]
        q: Query = d, m, (d, m)
        self.assertEqual(Euclidean([]).answer(*q), {0, 1})
        for method in (Expanded, Revisit):
            model = method(facts, timeout_ms=1000)
            self.assertEqual(model.answer(*q), {1})
            self.assertEqual(model.fallback_calls, 1)
