"""Test the Collection rule against every strict three-by-three answer sheet."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from graphlib import CycleError
from itertools import batched, permutations, product

from ai.inference.experiments.behavior.failed.landmarks.choices import (
    audit,
    check,
    crossings,
    infer,
    minimum,
    recorded,
    signs,
    survey,
)
from ai.inference.experiments.behavior.failed.landmarks.probes import measure


class TestChoices(unittest.TestCase):
    """Check both directions of the representation claim and the discovery procedure."""

    def test_replay(self) -> None:
        """Reconstruct both reported evaluations from the saved signs."""
        total = asked = correct = 0
        comparisons = []
        for _, words, grid in recorded():
            comparisons.append(check(grid))
            queries: set[tuple[int, int]] = set()

            def ask(
                i: int,
                j: int,
                *,
                responses: list[list[int]] = grid,
                log: set[tuple[int, int]] = queries,
            ) -> int:
                log.add((i, j))
                return responses[i][j]

            result = survey(len(grid), len(words), ask)
            total += len(grid) * len(words)
            asked += len(queries)
            correct += sum(
                x == grid[i][j]
                for i, row in enumerate(result)
                for j, x in enumerate(row)
            )
        self.assertEqual((total, asked, correct - asked), (3440, 1879, 1555))
        self.assertEqual(
            tuple(map(sum, zip(*comparisons, strict=True))), (2502, 2475, 6, 2350, 1102)
        )

    def test_all_sheets(self) -> None:
        """Construct realizable grids independently by ordering six values on a line."""
        possible = {
            tuple(1 if u > v else -1 for v in order[:3] for u in order[3:])
            for order in permutations(range(6))
        }
        self.assertEqual(len(possible), 230)
        for sheet in product((-1, 1), repeat=9):
            grid = [list(row) for row in batched(sheet, 3)]
            self.assertEqual(bool(crossings(grid)), sheet not in possible)
            if sheet not in possible:
                with self.assertRaises(CycleError):
                    minimum(grid)
                continue
            needed = 0
            for k, x in enumerate(sheet):
                flipped = (*sheet[:k], -x, *sheet[k + 1 :])
                needed += flipped in possible
                self.assertEqual(
                    infer(grid, *divmod(k, 3)), set() if flipped in possible else {x}
                )
            self.assertEqual(minimum(grid), needed)
            self.assertEqual(check(grid).matched, 9 - needed)
            self.assertEqual(survey(3, 3, lambda i, j, t=grid: t[i][j]), grid)

    def test_bank(self) -> None:
        """Check the necessary count, adaptive calls and the withheld loan answer."""
        grid = [
            [1, -1, -1],
            [-1, -1, -1],
            [1, -1, 1],
            [-1, -1, -1],
            [1, 1, 1],
            [-1, -1, -1],
            [1, 1, 1],
            [-1, -1, -1],
            [1, 1, 1],
            [-1, -1, -1],
        ]
        self.assertEqual(minimum(grid), 12)
        self.assertEqual(check(grid).matched, 18)
        called = set()

        def reader(i: int, j: int) -> float:
            self.assertNotIn((i, j), called)
            called.add((i, j))
            return grid[i][j]

        result = measure(10, 3, reader, adaptive=True)
        self.assertEqual(result["choices"], grid)
        self.assertEqual(len(called), 21)
        grid[2][0] = 0
        self.assertEqual(infer(grid, 2, 0), {1})
        grid[2][0] = -1
        self.assertEqual(infer(grid, 2, 0), {1})
        self.assertIn((0, 2, 0, 2), crossings(grid))

    def test_conflicting_chains(self) -> None:
        """Two paths can imply opposite decisions in a model that violates the rule."""
        grid = [[0, -1, 1], [-1, 1, 1], [1, -1, -1]]
        self.assertEqual(infer(grid, 0, 0), {-1, 1})
        self.assertGreater(check(grid).both, 0)
        with self.assertRaisesRegex(ValueError, "tie"):
            minimum(grid)

    def test_survey_audit(self) -> None:
        """Account for an incorrect inference and reject a concealed extra call."""
        gaps = [[1.0, -2.0], [-3.0, 4.0]]
        read: list[list[float | None]] = [[1.0, -2.0], [-3.0, None]]
        predictions = [[1, -1], [-1, -1]]
        self.assertEqual(audit(gaps, read, predictions), [(1, 1)])
        with self.assertRaisesRegex(ValueError, "replay"):
            audit(gaps, read, signs(gaps))
        read[1][1] = 4.0
        with self.assertRaisesRegex(ValueError, "schedule"):
            audit(gaps, read, predictions)

    def test_ties_are_not_assertions(self) -> None:
        """Refuse to construct a strict order from a tied logit pair."""
        self.assertEqual(signs([[1.0, 0.0], [0.0, -10.0]]), [[1, 0], [0, -1]])
        with self.assertRaisesRegex(ValueError, "strict"):
            survey(2, 2, lambda _i, _j: 0)
