"""Test the census against explicit article comparisons and exact determinants."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
PARAGRAPHS = (
    ("a", "x y z the a the T the . X y z the a the T the . unfinished row of tokens"),
    ("b", "x y z the a the T the . the a the the ."),
    ("a", "x y z the the a U the . the a b T the ."),
    ("c", "x y z the the a U the . the a b T the . the a b Q the the the ."),
)


def reference(name: str, width: int) -> list[int]:
    """Build full tuples first and then compare every observation with all others."""
    seen: list[tuple[tuple[str | int, ...], str, str]] = []
    for doc, text in PARAGRAPHS:
        for part in text.split(" .")[:-1]:
            row = part.split()
            anchors = [i for i, word in enumerate(row) if word == "the"]
            for i, target in enumerate(row):
                edges = i - len(row), i + 1
                key: tuple[str | int, ...]
                if name == "general":
                    if i < 3:
                        continue
                    key = (row[i - 3], *edges)
                else:
                    if len(anchors) < 2 or target == "the":
                        continue
                    if name == "triple" and len(anchors) != 3:
                        continue
                    offsets = [i - j for j in anchors]
                    if abs(offsets[0]) != 3:
                        continue
                    key = (offsets[0], *edges, offsets[-1], *offsets[1:-1])
                seen.append((key if width == 5 else key[:width], target, doc))
    shared = same = unique = 0
    unique_keys: set[tuple[str | int, ...]] = set()
    for key, target, doc in seen:
        others = {t for k, t, d in seen if k == key and d != doc}
        shared += bool(others)
        same += target in others
        if others and all(t == target for k, t, _ in seen if k == key):
            unique += 1
            unique_keys.add(key)
    return [
        len(seen),
        len({k for k, _, _ in seen}),
        len({(k, t) for k, t, _ in seen}),
        shared,
        same,
        len(unique_keys),
        unique,
    ]


def determinant(rows: list[list[int]]) -> int:
    """Expand along the first column."""
    if not rows:
        return 1
    return sum(
        (-1 if i % 2 else 1)
        * row[0]
        * determinant([r[1:] for r in rows[:i] + rows[i + 1 :]])
        for i, row in enumerate(rows)
    )


class DimensionsTest(unittest.TestCase):
    """Check each refinement and the recorded rank certificates."""

    def test_census(self) -> None:
        """Compare prefix grouping with independent enumeration."""
        with tempfile.TemporaryDirectory() as directory:
            exe = Path(directory) / "count"
            body = exe.with_suffix(".txt")
            ids = exe.with_suffix(".ids")
            body.write_text("".join(text + "\n" for _, text in PARAGRAPHS))
            ids.write_text("".join(doc + "\n" for doc, _ in PARAGRAPHS))
            subprocess.run(
                ["g++", "-std=c++20", HERE / "count.cpp", "-o", exe], check=True
            )
            output = subprocess.check_output([exe, body, ids], text=True)
        actual = [
            line.split()
            for line in output.splitlines()
            if line.startswith(("general ", "repeated ", "triple "))
        ]
        expected = [
            [name, str(width), *map(str, reference(name, width))]
            for name in ("general", "repeated", "triple")
            for width in (range(1, 4) if name == "general" else range(6))
        ]
        self.assertEqual(actual, expected)

    def test_affine_rank(self) -> None:
        """Certify full rank for signed ±3 and for the fixed +3 slice."""
        points = [
            [1, *map(int, line.split()[1:])]
            for line in (HERE / "counts.txt").read_text().splitlines()
            if line.startswith("point ")
        ]
        self.assertEqual(determinant(points[1:7]), -61356)
        plus = [[1, *p[2:]] for p in points if p[1] == 3]
        self.assertEqual(determinant(plus[:5]), -11784)
