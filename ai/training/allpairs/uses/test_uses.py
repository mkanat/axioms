"""Check witness identity, controls, closure and pair-distance indexing."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.allpairs.uses.global_pairs import COUNT, WIDTH, distances
from ai.training.allpairs.uses.matrix import SCALE, Cell, transpose
from ai.training.allpairs.uses.run import redact
from ai.training.allpairs.uses.sample import TEMP, accelerated


class TestUses(unittest.TestCase):
    """Check operations independently of the judgment panel."""

    def test_same_columns(self) -> None:
        """A change of witnesses can preserve all focus distances."""
        a = {-1: {11: 1, 21: 2}, 1: {11: 3, 21: 4}}
        b = {-1: {11: 1, 21: 2}, 1: {11: 4, 21: 3}}
        wanted = {1, 2, 3, 4}
        self.assertEqual(Cell(transpose(a), wanted).compare(1, 3)[0], SCALE)
        self.assertEqual(Cell(transpose(b), wanted).compare(1, 3)[0], 0)
        self.assertEqual(transpose({1: {11: 1}, 2: {11: 1}}), {11: {1}})

    def test_closure(self) -> None:
        """A shared third can exist without a shared witness."""
        cell = Cell(
            {11: {1, 2}, 21: {1, 2}, 31: {2, 3}, 41: {2, 3}, 51: {3, 4}}, {1, 2, 3, 4}
        )
        witness, third, best, full = cell.compare(1, 3)
        self.assertEqual((witness, best, full), (0, 1, 1))
        self.assertGreater(third, 0)
        self.assertEqual(cell.compare(1, 4), (0, 0, 0, 0))

    def test_redaction(self) -> None:
        """Even words shared only between the alternatives disappear."""
        self.assertEqual(
            redact(frozenset({1, 2}), frozenset({2, 3}), frozenset({2, 3, 4})),
            ({1}, set(), {4}),
        )

    def test_positions(self) -> None:
        """Count repetitions and respect boundaries and direction."""
        data = array(
            "I",
            [
                1,
                2,
                1,
                0,
                2,
                0,
                1,
                2,
                0,
                1,
                *([4] * (WIDTH - 1)),
                2,
                0,
                1,
                *([4] * WIDTH),
                2,
            ],
        )
        result = distances([{1, 2}], [data])
        self.assertEqual(result[2][1], 4 * COUNT + 1 + (1 << WIDTH) + (1 << WIDTH - 1))
        self.assertEqual(
            result[1][2], 4 * COUNT + 1 + (1 << WIDTH) + (1 << 2 * WIDTH - 1)
        )

    @unittest.skipUnless((TEMP / "scan").is_file(), "optional scanner")
    def test_helper(self) -> None:
        """Compare the two implementations across a buffer boundary."""
        groups = [{1, 3, 5}, {2, 3, 6}]
        data = (
            array("I", [0]) * ((1 << 20) - 13)
            + array("I", [0, 1, 2, 3, 1, 2, 3, 5, 6, *([1, 3] * 20), 8]) * 3
        )
        with TemporaryDirectory() as folder:
            text = Path(folder) / "text"
            text.write_bytes(data.tobytes())
            self.assertEqual(accelerated(groups, text), distances(groups, [data]))


if __name__ == "__main__":
    unittest.main()
