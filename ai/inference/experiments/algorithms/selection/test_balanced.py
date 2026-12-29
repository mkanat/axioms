"""Check the balanced selection workloads against exact linear arithmetic."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from itertools import starmap
from unittest import TestCase

from ai.inference.experiments.algorithms.selection.balanced import suites


class BalancedTests(TestCase):
    """Each trial provides witnessed answers, and usually complete references."""

    def test_suites(self) -> None:
        """Check that all methods return complete sets and preserve control rates."""
        forced_counts = {
            "odd": 40,
            "even": 0,
            "unanimous": 24,
            "opposed": 0,
            "orders": 24,
            "extra": 24,
            "regrouped": 12,
        }
        for suite, (generate, methods) in suites().items():
            case = generate(768523)
            self.assertEqual(case, generate(768523))
            self.assertTrue(any(isinstance(p, tuple) for p, *_ in case.facts))
            linear = methods["Linear"](case)
            exact = list(starmap(linear.answer, case.questions))
            if case.complete:
                self.assertEqual(exact, case.reference)
                self.assertEqual(sum(len(s) == 1 for s in exact), forced_counts[suite])
            else:
                self.assertEqual(suite, "grid")
                for witness, ans in zip(case.reference, exact, strict=True):
                    self.assertLessEqual(witness, ans)
            for name, build in methods.items():
                with self.subTest(suite=suite, method=name):
                    answer = build(case).answer
                    self.assertEqual(list(starmap(answer, case.questions)), exact)

    def test_late_premise(self) -> None:
        """The final sum must leave every query and its correct result intact."""
        cases = suites()
        base = cases["orders"][0](1234)
        extra = cases["extra"][0](1234)
        self.assertEqual(extra.facts[:-1], base.facts)
        self.assertEqual(extra.questions, base.questions)
        self.assertEqual(extra.reference, base.reference)
