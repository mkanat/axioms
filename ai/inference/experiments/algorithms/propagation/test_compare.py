"""Check deadline accounting and the validation of paired records."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms.propagation.compare import (
    BUDGET_NS,
    Run,
    completions,
    validate,
)


class AnalysisTests(TestCase):
    """Late completions can still reveal an error in an answer."""

    def test_budget(self) -> None:
        """Treat overshoots as missing but still compare returned masks."""
        first = Run(1, 5, 1, 0, BUDGET_NS, "3")
        second = Run(1, 5, 1, 1, BUDGET_NS + 1, "3")
        self.assertTrue(first.finished(limited=True))
        self.assertFalse(second.finished(limited=True))
        self.assertEqual(second.cost(limited=True), BUDGET_NS)
        self.assertEqual(second.cost(limited=False), BUDGET_NS + 1)
        record = {"a": first, "b": second}
        validate(record, ("a", "b"), limited=True)
        self.assertEqual(completions([record], "a", "b", limited=True), (0, 1, 0))
        for invalid in [
            second._replace(seed=2),
            second._replace(order=0),
            second._replace(masks="7"),
        ]:
            with self.assertRaises(ValueError):
                validate({"a": first, "b": invalid}, ("a", "b"), limited=True)

    def test_no_answers(self) -> None:
        """Retain double timeouts. Reject an impossible mask even on agreement."""
        for mask in ("", "5"):
            a = Run(17, 2, 1, 0, 26, mask)
            record = {"a": a, "b": a._replace(order=1)}
            with self.assertRaises(ValueError):
                validate(record, ("a", "b"), limited=False)
            if not mask:
                validate(record, ("a", "b"), limited=True)
                self.assertEqual(a.cost(limited=True), BUDGET_NS)
                self.assertEqual(
                    completions([record], "a", "b", limited=True), (0, 0, 0)
                )
