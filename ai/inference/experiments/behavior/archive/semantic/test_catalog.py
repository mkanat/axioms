"""Exhaustive checks of fixed-anchor deduction on five items."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.
from __future__ import annotations

from itertools import combinations, pairwise, permutations, product
from unittest import TestCase

from ai.inference.experiments.behavior.archive.semantic.catalog import (
    CycleError,
    proof,
    retain,
)


class TransitivityTests(TestCase):
    """Accept exactly the strict orders. Check witnesses against observed facts."""

    def test_every_five_item_assignment(self) -> None:
        """Verify every proof and every rejected three-cycle independently."""
        pairs = list(combinations(range(5), 2))
        accepted: set[bytes] = set()
        for answers in product((False, True), repeat=len(pairs)):
            wins = {
                (a, b) if first else (b, a)
                for (a, b), first in zip(pairs, answers, strict=True)
            }
            try:
                chain = retain(5, answers)
            except CycleError as cycle:
                a, b, c = cycle.items
                self.assertLessEqual({(a, b), (b, c), (c, a)}, wins)
                continue
            accepted.add(chain)
            for a, b in wins:
                path = proof(chain, a, b)
                self.assertEqual((path[0], path[-1]), (a, b))
                self.assertEqual(proof(chain, b, a), path)
                self.assertLessEqual(set(pairwise(path)), wins)
        self.assertEqual(accepted, {bytes(p) for p in permutations(range(5))})

    def test_unanswered(self) -> None:
        """Missing answers and out-of-domain questions cannot be silently guessed."""
        with self.assertRaises(ValueError):
            retain(3, [True, False])
        with self.assertRaises(ValueError):
            proof(bytes([2, 0, 1]), 0, 3)
        with self.assertRaises(ValueError):
            proof(bytes([2, 0, 1]), 2, 2)
