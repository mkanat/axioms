"""Check the timed comparison design without relying on elapsed time."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms.propagation.propagate import legal
from ai.inference.experiments.algorithms.selection.timed import reference, suites


class TimedTests(TestCase):
    """Exercise unforced, forced and two-answer cases."""

    def test_cases(self) -> None:
        """Every sample has exactly one question and three policy variants."""
        for name, (make, methods) in suites().items():
            with self.subTest(name=name):
                self.assertTrue(
                    {"Select", "Rules", "Adaptive", "Hybrid"} <= methods.keys()
                )
                case = make(11)
                (q,) = case.questions
                self.assertTrue(legal(*q))
                self.assertTrue(all(legal(p, x, y) for p, x, y, _ in case.facts))
                self.assertEqual(case, make(11))

    def test_examples(self) -> None:
        """The selectors must return the entire answer set on easy cases."""
        registry = suites()
        for name in ("triple", "feedback", "partial", "open"):
            make, methods = registry[name]
            case = make(23)
            expected = reference(name, case, 23)
            for method in ("Select", "Rules", "Adaptive"):
                with self.subTest(name=name, method=method):
                    actual = methods[method](case).answer(*case.questions[0])
                    self.assertEqual(actual, expected)
