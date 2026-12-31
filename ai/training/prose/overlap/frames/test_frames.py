"""Verify radius matching and all depths of extensions toward distant origins."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.overlap.frames.audit import confirm, replay
from ai.training.prose.overlap.frames.run import QUERY, SITES, frames
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.test_overlap import Book


class Tests(unittest.TestCase):
    """Run the two production programs with small and deliberately awkward inputs."""

    select: ClassVar[Path]
    observe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile one copy of each stage."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        dest = Path(temp.name)
        (dest / "frames").mkdir()
        cls.select = compile_scan("frames/select", dest)
        cls.observe = compile_scan("frames/observe", dest)

    def test_selection(self) -> None:
        """An exact match on either next Mass should disqualify shorter radii."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            held = root / "prose" / "dev"
            save(root / "links" / "index" / "counts", [0] * 100)
            save(root / "prose" / "overlap" / "dev.rows", [0] * 4)
            save(held / "pages", [0, 1])
            (held / "letters").write_bytes(bytes([0] + [1] * 98))
            for k in range(2, 6):
                a = (1,) * 16 + (21,) + (2,) * 16
                b = (3,) * (16 - k) + (1,) * k + (22,) + (2,) * k + (4,) * (16 - k)
                encode(held, [a, b])
                subprocess.run(
                    [self.select, root, "dev", root / "sample"],
                    capture_output=True,
                    check=True,
                )
                actual = list(frames(root))
                self.assertEqual(len(actual), 1)
                self.assertEqual(actual[0].k, k)
                self.assertEqual({actual[0].a, actual[0].b}, {18, 52})
                self.assertEqual(actual[0].sparse, 1)

    def measure(self, work: Path, items: Book) -> Book:
        """Ask for the same and opposite orientations and all inner lengths."""
        (work / "queries").write_bytes(b"".join(starmap(QUERY.pack, items)))
        subprocess.run(
            [self.observe, work / "text", work / "queries", work / "sites"],
            capture_output=True,
            check=True,
        )
        confirm(work / "text", work)
        return list(read(SITES, work / "sites"))

    def test_nested(self) -> None:
        """A later occurrence may make exactly one extra position possible."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            inner = (1, 2, 3, 4, 5)
            train: Book = []
            for n in range(6):
                train.append((11, *(99,) * (7 - n), *inner[:n][::-1], 22))
            train.extend(
                [
                    (22, *(8,) * 7, 11),
                    (11, 1, 2, 3, 4, 5, 8, 8, 22),
                    (11, 1, 2, 3, 4, 6, 8, 8, 22),
                ]
            )
            encode(work, train)
            direct = (8, 1, 5, 11, 22, *inner)
            outputs = self.measure(
                work,
                [
                    direct,
                    (8, 0, 5, 11, 22, *inner),
                    (8, 0, 5, 11, 22, 1, 2, 3, 4, 6),
                    (8, 0, 2, 11, 22, 1, 2, 0, 0, 0),
                    (8, 1, 5, 22, 11, *inner),
                    direct,
                    (3, 0, 2, 99, 99, 99, 99, 0, 0, 0),
                ],
            )
            replay(work / "text", work)
            self.assertEqual(outputs[0], tuple(2 + 10 * n for n in range(7)))
            self.assertEqual(outputs[0], outputs[5])
            self.assertEqual(outputs[1][5], 72)
            self.assertEqual(outputs[2][5], 82)
            self.assertEqual(outputs[3][3:6], (0, 0, 0))
            self.assertEqual(outputs[4][6], 2)

    def test_boundary(self) -> None:
        """A distance-sixteen pair can straddle a read block but never End."""
        with TemporaryDirectory() as temp:
            work = Path(temp)
            chunk = 4_194_304
            raw: array[int] = array("I", (0, 0))
            raw.extend(array("I", [9]) * (chunk - 5))
            raw.extend((0, 11, 1, 2, *(8,) * 13, 22, 0, 33, 44, 55, 0))
            (work / "text").write_bytes(raw.tobytes())
            good, bad = self.measure(
                work,
                [(16, 0, 2, 11, 22, 1, 2, 0, 0, 0), (3, 0, 2, 22, 44, 33, 33, 0, 0, 0)],
            )
            self.assertEqual(good[:3], (chunk - 2,) * 3)
            self.assertEqual(bad, (0,) * 7)
