"""Check reflected order graphs against all orientations on three subjects."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
from __future__ import annotations

from collections import defaultdict
from itertools import product, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.cycles import Signed, suites

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query


def _sign(v: int) -> int:
    return int(v > 0) - int(v < 0)


class SignedTests(TestCase):
    """Check both graph indexes including unseen subjects and negative labels."""

    def test_all_records(self) -> None:
        """Every realizable record on three subjects, with any decisions omitted.

        Replacing successive distinct nonzero absolute scores by 1, 2, 3
        preserves all signs. Enumerate that grid and group by observed facts.
        """
        subjects: list[Point] = [-1, 0, 1, (-1, 0), (0, 1), (1, -1)]
        answers: dict[tuple[int, ...], list[set[int]]] = defaultdict(
            lambda: [set() for _ in subjects]
        )
        for a, b, c in product(range(-3, 4), repeat=3):
            signs = tuple(map(_sign, (a, b, c, a + b, b + c, c + a)))
            for key in product(*[(s, 2) for s in signs]):
                for group, v in zip(answers[key], signs, strict=True):
                    group.add(v)
        for record, truth in answers.items():
            facts: list[Decision] = [
                (p, 2, 3, s) for p, s in zip(subjects, record, strict=True) if s != 2
            ]
            for closure in (False, True):
                graph = Signed(facts, closure=closure)
                for p, allowed in zip(subjects, truth, strict=True):
                    self.assertEqual(graph.answer(p, 2, 3), allowed)
                    self.assertEqual(graph.answer(p, 3, 2), {-v for v in allowed})

    def test_zero(self) -> None:
        """Two independent positive scores force a positive sum without a direct path."""
        graph = Signed([(2, 0, 1, 1), (3, 1, 0, -1)])
        self.assertEqual(graph.answer((2, 3), 0, 1), {1})
        self.assertEqual(graph.answer((2, 4), 0, 1), {-1, 0, 1})

    def test_scope(self) -> None:
        """Restrictions must apply to every premise as well as the target."""
        for q in [
            (0, 0, 1),
            ((0, 2), 0, 1),
            ((3, 3), 0, 1),
            ((2, (2, 3)), 0, 1),
            (2, 0, (1, 3)),
            (2, 0, 3),
        ]:
            query: Query = q
            with self.assertRaises(ValueError):
                Signed([(2, 0, 1, 0), (*query, -1)])
            with self.assertRaises(ValueError):
                Signed([(2, 0, 1, 0)]).answer(*query)

    def test_benchmarks(self) -> None:
        """Exercise the expected sets against the independent balanced solver."""
        for generate, _ in suites().values():
            case = generate(35)
            for model in (
                Linear(case.facts),
                Signed(case.facts),
                Signed(case.facts, closure=True),
            ):
                self.assertEqual(
                    list(starmap(model.answer, case.questions)), case.reference
                )
