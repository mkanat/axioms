"""Compare the scanner with exhaustive paragraph-local enumeration."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.depth.report import Credit, Level, panels
from ai.training.prose.overlap.depth.run import layout
from ai.training.prose.overlap.run import compile_scan


class DepthTest(unittest.TestCase):
    """Include repetitions, overlapping windows, short rows and missing words."""

    def test_shapes(self) -> None:
        """Verify the number of comparisons to make on each row."""
        for n, counts in ((6, (20, 15, 6, 1)), (10, (40, 45, 24, 5))):
            for k, expected in enumerate(counts, start=3):
                shapes = layout(n, k)
                self.assertEqual(len(shapes), expected)
                self.assertEqual(sum(s[-1] == 5 for s in shapes), (10, 10, 5, 1)[k - 3])
                self.assertEqual(
                    sum(s[-1] - s[0] == k - 1 for s in shapes),
                    7 - k if n == 6 else k - 1,
                )

    def test_subset_scores(self) -> None:
        """Retain exact ties, gains and the smaller-set comparison."""
        level = Level(6, 4)
        first = level.prior | level.all
        second = level.prior | level.tight
        other = level.all
        choices = dict(panels([first, second, other], level, 0))
        self.assertNotIn("alpha", choices)
        self.assertEqual(len(choices["previous"]), 2)
        self.assertEqual(len(choices["same"]), 3)
        tally = Credit()
        tally.add(level, choices["all"])
        self.assertEqual(tally.points, [1 / 3, 1 / 2, 1 / 2, 1 / 2, 1.0])
        self.assertEqual((tally.gained, tally.lost), (1, 0))
        self.assertEqual((tally.actual, tally.only, tally.others), (1, 0, 1))

    def test_exchange(self) -> None:
        """Verify the first-position and successive tie-break calculations."""
        level = Level(10, 5)
        self.assertEqual(
            level.scores(-1, -1),
            (
                8,
                40,
                48,
                8 * 128 + 48,
                (80 * 128 + 90) * 128 + 48,
                2,
                10,
                (20 * 128 + 20) * 128 + 10,
            ),
        )
        self.assertEqual(level.scores(level.all & ~level.first)[6], 0)

    def test_first(self) -> None:
        """Compare every first hit, including negatives and the read boundary."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "depth").mkdir()
            source = work / "in"
            source.mkdir()
            head = [0, 0, 1, 2, 1, 2, 0, 2, 0, 2, 1, 2, 1, 2, 2, 0]
            tail = [1, 1, 1, 2, 1, 1, 0, 2, 2, 2, 2, 1, 2, 2, 0]
            offset = 4_194_304 - 3
            with (work / "text").open("wb") as stream:
                array("I", head).tofile(stream)
                stream.seek(4 * offset)
                array("I", tail).tofile(stream)
            inputs = {"orders": 6, "cross": 10}
            for name, n in inputs.items():
                with (source / name).open("wb") as data:
                    for words in product((1, 2), repeat=n):
                        array("I", words).tofile(data)
                    array("I", [4_000_000_000] * n).tofile(data)
            subprocess.run(
                [compile_scan("depth/observe", work), work / "text", source, work],
                check=True,
            )
            for name, n in inputs.items():
                words = numbers(source / name)
                witness = numbers(work / name)
                expected = array("I")
                shapes = [s for k in (4, 5, 6) for s in layout(n, k)]
                for row in range(0, len(words), n):
                    for shape in shapes:
                        span = shape[-1] - shape[0] + 1
                        expected.append(
                            next(
                                (
                                    base + start
                                    for part, base in ((head, 0), (tail, offset))
                                    for start in range(len(part) - span + 1)
                                    if 0 not in part[start : start + span]
                                    and all(
                                        part[start + i - shape[0]] == words[row + i]
                                        for i in shape
                                    )
                                ),
                                0,
                            )
                        )
                self.assertEqual(expected, witness)
