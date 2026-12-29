"""Check complete answer sets and local proof counts on balanced queries."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import starmap
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.propagation.crossover import suites
from ai.inference.experiments.algorithms.propagation.integrated import Integrated


class CrossoverTests(TestCase):
    """Verify against independent score construction across all hit rates."""

    def test_controlled_rates(self) -> None:
        """Check forced sets in both orientations and unforced oppositions."""
        for cohort, (generate, methods) in suites().items():
            case = generate(42965)
            hits = 24 if cohort == "direct" else int(cohort[4:])
            self.assertEqual(sum(len(r) == 1 for r in case.reference), hits)
            for name, build in methods.items():
                with self.subTest(cohort=cohort, method=name):
                    model = build(case)
                    self.assertEqual(
                        list(starmap(model.answer, case.questions)), case.reference
                    )
                    if isinstance(model, Integrated):
                        self.assertEqual(model.fallback_calls, 24 - hits)
                    if isinstance(model, Agreement):
                        self.assertEqual(
                            model.hits,
                            hits if name == "Seeded" or cohort == "direct" else 0,
                        )
