"""Test renaming, restart handling and the held-out design."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion,private-member-access]
from __future__ import annotations

from itertools import permutations
from typing import TYPE_CHECKING
from unittest import TestCase
from unittest.mock import patch

from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.propagation import confirm, reroute
from ai.inference.experiments.algorithms.propagation.randomized import generate
from ai.inference.experiments.algorithms.replay import by_gram

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.geometry import Decision, Row


class RestartTests(TestCase):
    """Equivalent labels preserve results, including the cost of failed attempts."""

    def test_round_trip(self) -> None:
        """Check canonical representation when both pair endpoints move."""
        row = {(0, 1): 2, (1, 3): -3, (2, 3): 1}
        for labels in permutations(range(4)):
            mapping = dict(enumerate(labels))
            inverse = {v: k for k, v in mapping.items()}
            changed = reroute._rename(row, mapping)
            self.assertTrue(all(a < b for a, b in changed))
            self.assertEqual(reroute._rename(changed, inverse), row)

    def test_retry(self) -> None:
        """A timeout on the first orientation must retry the full question."""
        case = generate(0, 4, 8)
        expected = by_gram(case)
        original = Hybrid._infer  # pyrefly: ignore[protected-access]  # Simulate a single stalled attempt.
        attempts: list[Row] = []

        def once(q: Row, facts: list[Decision], deadline: float) -> frozenset[int]:
            attempts.append(q)
            if len(attempts) == 1:
                raise TimeoutError
            return original(q, facts, deadline)

        with patch.object(Hybrid, "_infer", side_effect=once):
            answer = reroute.Restart(case.facts).answer(*case.questions[0])
        self.assertEqual(expected, answer)
        self.assertGreaterEqual(len(attempts), 2)
        self.assertNotEqual(attempts[0], attempts[1])

    def test_stalled(self) -> None:
        """Repeated failures must not imply a forced answer."""
        case = generate(0, 4, 8)
        with (
            patch.object(Hybrid, "_infer", side_effect=TimeoutError),
            self.assertRaises(TimeoutError),
        ):
            reroute.Restart(case.facts).answer(*case.questions[0])

    def test_design(self) -> None:
        """The confirmation includes exactly two methods on a fresh five-Entity case."""
        design = confirm.suites()
        self.assertEqual(set(design), {"five"})
        sample, methods = design["five"]
        self.assertEqual(set(methods), {"Elimination", "Restart"})
        self.assertEqual(sample(42), generate(42, 5, 6))
