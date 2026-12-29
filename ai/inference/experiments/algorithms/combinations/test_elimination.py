"""Cross-check the linear projection and the geometric fallback."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from time import perf_counter
from unittest import TestCase

from ai.inference.experiments.algorithms.combinations.elimination import (
    Elimination,
    chain,
    project,
)
from ai.inference.experiments.algorithms.geometry import Hybrid


class EliminationTests(TestCase):
    """Include ties and strict answers in both orientations."""

    def test_projection(self) -> None:
        """Use x,y,z for the three squared distances of a triangle."""
        x, y, z = (0, 1), (0, 2), (1, 2)
        tie = {x: 4, y: -1}
        self.assertEqual(project({x: 1, y: -1}, [(tie, 0)], perf_counter() + 1), {-1})
        self.assertEqual(project({x: -1, y: 1}, [(tie, 0)], perf_counter() + 1), {1})
        self.assertEqual(
            project({x: 1, z: -1}, [(tie, 0), ({y: 1, z: -4}, 0)], perf_counter() + 1),
            {0},
        )
        self.assertIsNone(project({x: 1, z: -1}, [(tie, 0)], perf_counter() + 1))

    def test_chains(self) -> None:
        """Check the direct answer on chains with random ties and permutations."""
        for size in (4, 7):
            for seed in range(20):
                case = chain(seed, size)
                result = Elimination(case.facts).answer(*case.questions[0])
                self.assertEqual(result, case.reference[0])
                if size == 4:
                    self.assertEqual(
                        result, Hybrid(case.facts).answer(*case.questions[0])
                    )

    def test_fallback(self) -> None:
        """Do not report three answers solely on the strength of the relaxation."""
        for sign, expected in ((-1, {-1}), (0, {-1, 0}), (1, {-1, 0, 1})):
            model = Elimination([(0, 1, (0, 2), sign)])
            self.assertEqual(model.answer(1, 0, 2), expected)
            self.assertEqual(model.answer(1, 2, 0), {-x for x in expected})

    def test_timeout(self) -> None:
        """Share one deadline with Hybrid."""
        with self.assertRaises(TimeoutError):
            Elimination([(0, 1, (0, 2), 0)], timeout_ms=0).answer(1, 0, 2)
