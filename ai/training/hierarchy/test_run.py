"""Check paragraph alignment, insertion arithmetic and tied decisions."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from itertools import product

from ai.training.hierarchy.run import evaluate, observe, placements


def support(rows: list[set[str]], counts: list[int]) -> int:
    """Sum the whole document directly, with the last offset as reference."""
    return sum(
        (counts[j - i - 1] - counts[-1]) * len(row & rows[j])
        for i, row in enumerate(rows)
        for j in range(i + 1, min(len(rows), i + len(counts)))
    )


class PlacementTest(unittest.TestCase):
    """Test the score independently of any particular corpus."""

    def test_counts(self) -> None:
        """Each end of a window supplies an origin."""
        counts = [0, 0]
        observe([{"a"}, {"a", "b"}, {"b"}, {"b"}], counts)
        self.assertEqual(counts, [4, 2])

    def test_insertion(self) -> None:
        """Check all gaps against full rescoring, including overlapping ties."""
        insert = {"a", "b"}
        for arrangement in product(({"a"}, {"a", "b"}, {"c"}), repeat=5):
            rows = list(arrangement)
            for counts in ([1, 0], [12, 9, 6, 3, 2], [7, 9, 4]):
                _, _, net = placements(insert, rows, counts)
                self.assertEqual(
                    net,
                    [
                        support([*rows[:i], insert, *rows[i:]], counts)
                        - support(rows, counts)
                        for i in range(1, len(rows))
                    ],
                )

    def test_ties(self) -> None:
        """No evidence grants uniform credit, including for neighboring gaps."""
        result = evaluate("test", [0, 0, 0, 0], 2)
        self.assertEqual((result.exact, result.pair, result.near), (0.25, 0.5, 0.5))

    def test_reversal(self) -> None:
        """The pooled counts and scores cannot identify reading direction."""
        rows = [{"a"}, {"a", "b"}, {"c"}, {"b", "c"}, {"b"}]
        counts = [0, 0, 0]
        reverse = [0, 0, 0]
        observe(rows, counts)
        observe(rows[::-1], reverse)
        self.assertEqual(counts, reverse)
        original = placements({"a"}, rows, counts)[2]
        reflected = placements({"a"}, rows[::-1], reverse)[2]
        self.assertEqual(original, reflected[::-1])
