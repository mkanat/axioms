"""Check the optimized training counts against the original implementation."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from itertools import permutations
from unittest import TestCase

from ai.training.allpairs.levels.run import Relations

from .run import Row, observe, scores


class TestIncidence(TestCase):
    """Verify repeated words, swapped roles, and all incidence patterns."""

    def test_observe(self) -> None:
        """Every possible incidence vector, with unequal multiplicities."""
        sets = [
            {str((k, m)) for k in range(16) if k & (1 << i) for m in range(k)}
            for i in range(4)
        ]
        for permutation in permutations(range(4)):
            reference = Relations()
            actual = Relations()
            reference.observe(sets, list(permutation))
            observe(actual, sets, list(permutation))
            self.assertEqual(reference, actual)
            values, hits = scores(sets, actual, actual)
            self.assertEqual(values["cross"], values["diagram"])
            self.assertEqual(hits["cross"], 4)

    def test_slots(self) -> None:
        """Six positions select the same Masses despite repeated tokens."""
        row = Row.make("A a B c c d")
        self.assertEqual(row.edges, row.full)
        self.assertEqual(row.spaced(6), row.full)
        row = Row.make("A a b c d e F")
        self.assertEqual(row.edges, {"a", "b", "d", "e", "f"})
        self.assertEqual(row.spaced(6), {"a", "b", "c", "d", "f"})
