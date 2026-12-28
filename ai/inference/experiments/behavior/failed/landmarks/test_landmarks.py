"""Independent checks of the coordinate controls and comparison-only inference."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import json
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

import torch
from ai.inference.experiments.behavior.failed.landmarks.contrast import (
    collections,
    fit,
    predict,
    replay,
    score,
)
from ai.inference.experiments.behavior.failed.landmarks.control import (
    DIRECTIONS,
    contextual,
    lengths,
    mask_counts,
    ordering,
    points,
    profile,
    turn,
)
from ai.inference.experiments.behavior.failed.landmarks.interaction import (
    compare,
    evaluate,
)
from ai.inference.experiments.behavior.failed.landmarks.projection import (
    LEFT,
    RIGHT,
    TARGET,
    Interval,
    Observer,
    locate,
)
from ai.inference.experiments.behavior.failed.landmarks.tables import double_turn
from ai.inference.experiments.behavior.failed.landmarks.translation import retain


class TestCoordinates(unittest.TestCase):
    """Separate information in a drawing from the axes chosen to write it down."""

    def test_four_drawings(self) -> None:
        """All four bank weights are present in each equivalent drawing."""
        original = points()
        expected = ((0, 1, 3, 3, 1), (0, 0, 1, 2, 1), (0, 0, 0, 1, 1), (0, 0, 0, 0, 1))
        for direction, counts in zip(DIRECTIONS, expected, strict=True):
            drawing = turn(original, direction)
            self.assertTrue(all(drawing[0]))
            self.assertEqual(lengths(drawing), lengths(original))
            self.assertEqual(contextual(drawing), (-1, -1, -1, 1, -1, -1))
            self.assertEqual(mask_counts(drawing), counts)
            self.assertEqual(profile(drawing), profile(original))

    def test_same_ordering(self) -> None:
        """A strict ordering of every individual distance leaves a Collection open."""
        for b, decision in zip(
            (Fraction(27, 4), Fraction(7), Fraction(8)), (1, 0, -1), strict=True
        ):
            drawing = points(b)
            self.assertEqual(ordering(drawing), ordering(points()))
            self.assertEqual(contextual(drawing)[0], decision)
            x, y, _ = profile(drawing)
            self.assertEqual(x.join(y).choice(), -decision)

    def test_whole_columns(self) -> None:
        """The integral change of axes multiplies each squared length by four."""
        for row in product(range(-2, 3), repeat=4):
            data = [*row, 1, 7, 5, -3]
            rotated = double_turn(data)
            self.assertEqual(sum(v * v for v in rotated), 4 * sum(v * v for v in data))
            self.assertEqual(double_turn(rotated), [4 * v for v in data])

    def test_moving_the_fill(self) -> None:
        """A translation commutes with deletion when the fill is translated too."""
        original = torch.tensor([1 / 32, -2 / 32, -7 / 32, 3 / 32], dtype=torch.float64)
        normalize = torch.nn.LayerNorm(4, dtype=torch.float64)
        for shift in (1 / 32, -1 / 32):
            for indices in ((), (2,), (1, 2), (0, 1, 2, 3)):
                base = retain(original, indices, 0)
                moved = retain(original + shift, indices, shift)
                self.assertTrue(torch.equal(moved, base + shift))
                torch.testing.assert_close(
                    normalize(moved), normalize(base), rtol=0, atol=1e-14
                )

    def test_difference_from_one_question(self) -> None:
        """Independently verify the gap from one mark comparing two other marks."""
        x, y, left, right = [4, -8], [2, 3], [5, 1], [-3, 2]
        actual = compare(x, y, left, right)
        expected = 8 * sum(
            (u - v) * (b - a) for u, v, a, b in zip(x, y, left, right, strict=True)
        )
        self.assertEqual(actual, expected)
        self.assertEqual(compare(y, x, left, right), -expected)
        moved = [[3 * v + 52 for v in row] for row in (x, y, left, right)]
        self.assertEqual(compare(*moved), 9 * expected)

    def test_fixed_and_contextual(self) -> None:
        """Distinguish an endpoint shift from a change in the order of prefixes."""
        refs = [[1, k] for k in range(4)] + [[-1, k] for k in range(4)]
        x = [[i, 5] for i in range(16)]
        y = [[i - 3, 6] for i in range(16)]
        labels = ["a"] * 4 + ["b"] * 4
        a = evaluate(refs + x + y, labels)
        self.assertEqual(a[:3], (16, 0, 0))
        self.assertEqual(a.least, a.greatest)
        b = evaluate(refs + x + list(reversed(y)), labels)
        self.assertGreater(min(b.increases, b.decreases), 0)
        self.assertEqual(b.reversals, 120)


class TestComparisons(unittest.TestCase):
    """Check adaptive measurement without relying on the teacher's projection."""

    def test_ranges(self) -> None:
        """Allow interior, exterior, exact, non-dyadic and endpoint projections."""
        for numerator in range(-40, 41):
            for denominator in (3, 4, 7):
                t = Fraction(numerator, denominator)
                oracle = Observer([12 * t - 4, 17], [-4, 1], [8, 1])
                p = locate(oracle.ask, bits=7)
                self.assertLessEqual(p.high - p.low, Fraction(1, 128))
                if p.low == p.high:
                    self.assertEqual(p.low, t)
                else:
                    self.assertLess(p.low, t)
                    self.assertLess(t, p.high)
                self.assertEqual(p.choice(), (2 * t > 1) - (2 * t < 1))

    def test_invalid_questions(self) -> None:
        """Reject malformed queries and unbounded requests."""
        obs = Observer([10, 3], [0, 0], [1, 0])
        with self.assertRaisesRegex(ValueError, "distinct representatives"):
            obs.ask(LEFT.join(RIGHT), LEFT, RIGHT)
        with self.assertRaisesRegex(ValueError, "same participant"):
            TARGET.join(TARGET)
        with self.assertRaisesRegex(ValueError, "budget"):
            locate(obs.ask, max_expansions=0)
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            locate(lambda _x, _a, _b: 0)

    def test_tie_and_abstention(self) -> None:
        """A finite budget can leave even a genuine equality undetermined."""
        a, b = (Observer([i, 4], [0, 0], [3, 0]) for i in (1, 2))
        result = fit([a.ask, b.ask], max_bits=8)
        self.assertIsNone(predict(result.bounds, (0, 1)))
        self.assertEqual(score(result.weights(), (0, 1)), 0)
        c, d = (Observer([i, 4], [0, 0], [4, 0]) for i in (1, 3))
        exact = fit([c.ask, d.ask])
        self.assertEqual(predict(exact.bounds, (0, 1)), 0)
        self.assertEqual(Interval(Fraction(0), Fraction(1, 2)).choice(), -1)

    def test_transcripts(self) -> None:
        """Recover the scalar decisions using only the 96 comparison streams."""
        saved: dict[str, list[str]] = json.loads(
            Path(__file__).with_name("answers.json").read_text(encoding="utf-8")
        )
        self.assertEqual(sum(len(x) for group in saved.values() for x in group), 1217)
        total = 0
        for answers in saved.values():
            learned = replay(answers)
            weights = learned.weights()
            for query in collections(len(answers)):
                total += 1
                value = score(weights, query)
                self.assertEqual(
                    predict(learned.bounds, query), (value > 0) - (value < 0)
                )
        self.assertEqual(total, 10800)
        with self.assertRaisesRegex(ValueError, "truncated"):
            replay(["L", "R"])
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            replay([s + "R" for s in saved["bank"]])
