"""Check the exact verifier without a language model checkpoint."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from bisect import bisect_right
from itertools import product
from unittest import TestCase

import numpy as np
from ai.inference.experiments.compression.failed.recovery.adaptive import question
from ai.inference.experiments.compression.failed.recovery.observe import (
    transitive_count,
)
from ai.inference.experiments.compression.failed.recovery.proof import (
    LEVELS,
    bounds,
    comparisons,
    finish,
    forced,
    slack,
)
from ai.inference.experiments.compression.failed.recovery.restore import units
from ai.inference.experiments.compression.failed.recovery.solve import recover
from numpy import arange, asarray, eye, float16, frombuffer, int64, uint16


class Identification(TestCase):
    """Test uniqueness, integer bounds and explicit refusal conditions."""

    def test_disjoint_chains(self) -> None:
        """Two consecutive links give three facts, three give six."""
        self.assertEqual(transitive_count(asarray([4, 0, 5, 3, 1], dtype=int64)), 9)

    def test_query(self) -> None:
        """References at 0 and 1 switch order between grid values 0 and 1."""
        offsets = asarray([0, 1], dtype=int64)
        cut = bisect_right(LEVELS, 0)
        i, j = question(offsets, offsets, cut)
        self.assertEqual((i, j), (0, 1))
        for x in LEVELS:
            self.assertEqual(x**2 < (x - 1) ** 2, x <= 0)
        with self.assertRaisesRegex(ValueError, "no strict"):
            question(offsets, offsets * 0, cut)

    def test_all_finite_levels(self) -> None:
        """Compare the verifier's grid to all 65,536 binary16 bit patterns."""
        values = frombuffer(arange(65536, dtype=uint16).tobytes(), dtype=float16)
        actual = {int(x) for x in units(values[np.isfinite(values)])}
        self.assertEqual(tuple(sorted(actual)), LEVELS)
        self.assertEqual(len(actual), 63487)

    def test_two_unknowns(self) -> None:
        """Use four genuine anchored judgments in deliberately scrambled order."""
        near = asarray([[0, -3], [2, 0], [2, 0], [0, -3]], dtype=int64)
        far = asarray([[0, -4], [3, 0], [1, 0], [0, -2]], dtype=int64)
        a, b = comparisons(near, far)
        result, rounds = recover(a, b)
        self.assertEqual(tuple(result), (2, -3))
        self.assertEqual(sum(rounds), 2)
        for x in product(range(-5, 6), repeat=2):
            candidate = asarray(x, dtype=int64)
            all_closer = all(
                sum((z - u) ** 2 for z, u in zip(x, p, strict=True))
                < sum((z - v) ** 2 for z, v in zip(x, q, strict=True))
                for p, q in zip(near, far, strict=True)
            )
            self.assertEqual(all_closer, bool((slack(a, b, candidate) >= 0).all()))
            self.assertEqual(all_closer, x == (2, -3))

    def test_signed_zero(self) -> None:
        """Refuse to infer the sign of zero from Euclidean comparisons."""
        a, b = comparisons(
            asarray([[0], [0]], dtype=int64), asarray([[1], [-1]], dtype=int64)
        )
        with self.assertRaisesRegex(ValueError, "signed zeros"):
            recover(a, b)

    def test_nondiagonal(self) -> None:
        """Independently enumerate solutions inside intersecting slanted strips."""
        a = asarray([[4, 2], [-1, 4], [-4, 1], [1, -4]], dtype=int64)
        b = asarray([12, 10, 2, 3], dtype=int64)
        center = asarray([1, 1], dtype=int64)
        box = bounds(a, b, center, eye(4, dtype=int64))
        if box is None:
            self.fail("Expected strictly dominant rows")
        feasible = []
        for u, v in product(range(-8, 9), repeat=2):
            if (
                4 * u + 2 * v <= 12
                and -u + 4 * v <= 10
                and -4 * u + v <= 2
                and u - 4 * v <= 3
            ):
                feasible.append((u, v))
                for value, (lower, upper) in zip((u, v), box, strict=True):
                    self.assertTrue(lower <= value <= upper)
        self.assertGreater(len(feasible), 1)
        self.assertEqual(finish(a, b, box), {})

    def test_joint(self) -> None:
        """Only one pair of the four separate interval candidates is feasible."""
        box = [(1, 2), (3, 4)]
        self.assertEqual(forced(box), {})
        a, b = asarray([[1, 1]], dtype=int64), asarray([4], dtype=int64)
        self.assertEqual(finish(a, b, box), {0: 1, 1: 3})
        self.assertEqual(finish(a, asarray([5], dtype=int64), box), {})

    def test_insufficient_or_invalid(self) -> None:
        """Reject negative multipliers, unchecked overflow and empty intervals."""
        a, b = asarray([[1], [-1]], dtype=int64), asarray([2, 2], dtype=int64)
        center = asarray([0], dtype=int64)
        with self.assertRaisesRegex(ValueError, "negative"):
            bounds(a, b, center, -eye(2, dtype=int64))
        self.assertIsNone(bounds(a, b, center, asarray([[1, 1], [1, 1]], dtype=int64)))
        with self.assertRaises(OverflowError):
            slack(a, b, asarray([-(1 << 63)], dtype=int64))
        with self.assertRaises(OverflowError):
            comparisons(asarray([[1 << 40]], dtype=int64), asarray([[0]], dtype=int64))
        with self.assertRaisesRegex(ValueError, "no finite"):
            forced([(2049, 2049)])
