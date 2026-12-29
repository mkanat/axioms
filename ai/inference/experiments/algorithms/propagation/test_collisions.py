"""Check conditional collisions and compare with coordinate inference."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import TestCase
from unittest.mock import patch

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.propagation import collisions, weakbench

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class CollisionTests(TestCase):
    """Only actual contradictions under the proposed tie justify deleting it."""

    def test_shared_center(self) -> None:
        """A midpoint of both AC and CD would force A=D."""
        facts: list[Decision] = [(0, 1, (0, 2), 0), (2, 1, (2, 3), 0)]
        local = weakbench.Local(facts, weak=True, prune=True)
        self.assertEqual(local.answer(1, 0, 3), {-1})
        self.assertEqual(local.bound, {-1, 0})
        self.assertEqual(
            geometry.Euclidean(facts, timeout_ms=5000).answer(1, 0, 3), {-1}
        )

    def test_different_centers(self) -> None:
        """A=-1, B=0, C=1, D=2 or -2 witnesses BA=CD or BA<CD."""
        facts: list[Decision] = [(0, 1, (0, 2), 0), (1, 2, (1, 3), 0)]
        for solver in (collisions.Collision, geometry.Euclidean):
            self.assertEqual(
                solver(facts, timeout_ms=5000).answer((1, 2), (0, 2), (1, 3)), {-1, 0}
            )

    def test_direct(self) -> None:
        """Check both orientations, even when exact geometry is unavailable."""
        with patch.object(geometry, "_possible", side_effect=AssertionError("solver")):
            for kind in ("double", "chain", "hidden", "weak"):
                generate, methods = collisions.suites()[kind]
                for seed in range(12):
                    case = generate(seed)
                    p, x, y = case.questions[0]
                    model = methods["Collision"](case)
                    self.assertEqual(model.answer(p, x, y), case.reference[0])
                    self.assertEqual(
                        model.answer(p, y, x), {-v for v in case.reference[0]}
                    )

    def test_surviving_tie(self) -> None:
        """Fallback preserves a realizable tie, including a forced one."""
        for kind in ("partial", "tie"):
            generate, methods = collisions.suites()[kind]
            for seed in range(4):
                case = generate(seed)
                self.assertEqual(
                    methods["Collision"](case).answer(*case.questions[0]),
                    case.reference[0],
                )
