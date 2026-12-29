"""Check propagation and the geometry still needed after a weak conclusion."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.propagation.weakbench import Local, suites


class LocalTests(TestCase):
    """Weak bounds can hide a forced tie or strict preference."""

    def test_bounds(self) -> None:
        """Verify the intended local ablations in both orientations."""
        sizes = {
            "strict": (1, 1),
            "weak": (3, 1),
            "partial": (3, 2),
            "hidden": (3, 2),
            "tie": (3, 2),
            "open": (3, 3),
        }
        for name, (plain, full) in sizes.items():
            generate, _ = suites()[name]
            case = generate(0)
            p, x, y = case.questions[0]
            expected = case.reference[0]
            self.assertEqual(geometry.Euclidean(case.facts).answer(p, x, y), expected)
            for weak, prune, size in (
                (False, False, plain),
                (True, False, full),
                (True, True, full),
            ):
                with self.subTest(name=name, weak=weak, prune=prune):
                    solver = Local(case.facts, weak=weak, prune=prune, timeout_ms=1000)
                    self.assertEqual(solver.answer(p, x, y), expected)
                    self.assertEqual(len(solver.bound), size)
                    self.assertLessEqual(expected, solver.bound)
                    self.assertEqual(solver.answer(p, y, x), {-s for s in expected})

    def test_chain(self) -> None:
        """A strict step at the end of four weak steps forces a strict answer."""
        generate, _ = suites()["chain"]
        for seed in range(20):
            case = generate(seed)
            solver = Local(case.facts, weak=True)
            self.assertEqual(solver.answer(*case.questions[0]), case.reference[0])
            self.assertEqual(solver.bound, case.reference[0])

    def test_timeout(self) -> None:
        """Even a successful graph proof must respect the time limit."""
        generate, _ = suites()["weak"]
        case = generate(1)
        solver = Local(case.facts, weak=True, timeout_ms=0)
        with self.assertRaises(TimeoutError):
            solver.answer(*case.questions[0])
