"""Check independently known results and distinguish rule hits from fallback."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]
from __future__ import annotations

from itertools import starmap
from random import Random
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.feedback import chain, mixed
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.propagate import legal

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Case, Point

type Position = tuple[float, float]


def _verify(case: Case, points: dict[int, Position]) -> int:
    """Evaluate every decision with exact dyadic coordinates and return query sign."""

    def coord(p: Point) -> Position:
        if isinstance(p, int):
            return points[p]
        x, y = coord(p[0])
        u, v = coord(p[1])
        return (x + u) / 2, (y + v) / 2

    def sign(p: Point, x: Point, y: Point) -> int:
        a, b = coord(p)

        def square(z: Point) -> float:
            u, v = coord(z)
            return (u - a) ** 2 + (v - b) ** 2

        delta = square(x) - square(y)
        return (delta > 0) - (delta < 0)

    if len(set(points.values())) != len(points) or any(
        sign(p, x, y) != v for p, x, y, v in case.facts
    ):
        raise ValueError(points)
    return sign(*case.questions[0])


class FeedbackTests(TestCase):
    """Exercise each source of feedback against independent data."""

    def test_participation(self) -> None:
        """All generated facts and questions have valid participants."""
        for case in (chain(42, batch=True), mixed(42), mixed(42, nested=True)):
            for p, x, y, _ in case.facts:
                self.assertTrue(legal(p, x, y))
            for q in case.questions:
                self.assertTrue(legal(*q))

    def test_chain(self) -> None:
        """Compare with Linear after changing only the middle preference."""
        for broken in (False, True):
            case = chain(11, broken=broken)
            self.assertEqual(
                list(starmap(Linear(case.facts).answer, case.questions)), case.reference
            )
            for repeat in (True, False):
                model = Integrated(case.facts, repeat=repeat)
                self.assertEqual(
                    list(starmap(model.answer, case.questions)), case.reference
                )
                self.assertEqual(model.fallback_calls, int(broken or not repeat))

    def test_nested(self) -> None:
        """Rewriting the fifth Entity lets the local and graph inference finish."""
        for nested in (False, True):
            case = mixed(613, nested=nested)
            ids = Random(613).sample(range(5), 5)
            positions: dict[int, Position] = {
                i: (x, 0) for i, x in zip(ids, (0, 1, 2, 6, 3), strict=True)
            }
            self.assertEqual(case.reference, [{_verify(case, positions)}])
            solver = Integrated(case.facts)
            self.assertEqual(
                list(starmap(solver.answer, case.questions)), case.reference
            )
            self.assertEqual(solver.fallback_calls, 0)
            self.assertGreaterEqual(solver.rounds, 2)

    def test_open(self) -> None:
        """Give three drawings witnessing every possible answer on the control."""
        ids = Random(7).sample(range(5), 5)
        case = mixed(7, broken=True)
        drawings = [
            [(0, 0), (1, 0), (2, 0), (1.5, 0)],
            [(0, 0), (0, 1), (2, 0), (1, 1)],
            [(0, 0), (-1, 0), (2, 0), (0, 1)],
        ]
        signs = {
            _verify(case, dict(zip(ids[:4], pts, strict=True))) for pts in drawings
        }
        self.assertEqual(signs, {-1, 0, 1})
        model = Integrated(case.facts)
        self.assertEqual(model.answer(*case.questions[0]), signs)
        self.assertEqual(model.fallback_calls, 1)
