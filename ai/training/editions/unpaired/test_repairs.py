# ruff: file-ignore[pytest-unittest-assertion]
"""Check that marginal improvements can arise on different prompts."""

from __future__ import annotations

import unittest

from ai.training.editions.unpaired.repairs import BASES, FIXES, cross, rows


class Crossed(unittest.TestCase):
    """Make each possible outcome occur exactly once."""

    def test_full_table(self) -> None:
        """Distinguish simultaneous and separate rescues, excluding one case."""
        masks = {
            name: sum(1 << i for i in range(64) if i & (1 << j))
            for j, name in enumerate((*BASES, *FIXES))
        }
        # Correct with Oracle and a source repair alone. Exclude just this prompt.
        remove = (1 << 2) + (1 << 4)
        counts = cross("six", ((1 << 64) - 1) ^ (1 << remove), masks)
        self.assertEqual(counts.total(), 63)
        self.assertEqual(counts[("six", 0, 0, 1, 2)], 0)
        chosen = [r for r in rows({"demo": counts}) if r[1:5] == ("six", 0, 0, 1)]
        self.assertEqual(chosen[0][5:], (7, 1, 1, 0, 1, 1, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
