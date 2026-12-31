"""Check the packed census against explicit rectangular matrices and pairs."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Entry = tuple[int, tuple[int, ...], tuple[tuple[int, ...], ...]]


def paragraphs() -> Iterator[tuple[int, list[int]]]:
    """Include rare names, repeats, translation, and a delayed split."""
    for doc in range(24):
        for _ in range(1 + doc % 2):
            positions = [doc + 4 * i for i in range(18)]
            if doc % 2:
                positions[0] += 1
                positions[1] -= 1
            yield doc, [p * 16 + i % 16 for i, p in enumerate(positions)]
        yield doc, [i * 16 + 15 for i in range(16 + doc % 3)]
        yield doc, [i * 16 + doc % 4 for i in range(4 + doc % 6)]


def entries(width: int) -> Iterator[Entry]:
    """Build each entire distance matrix, scaled by subinterval size."""
    for doc, row in paragraphs():
        for i in range(len(row) - width + 1):
            window = row[i : i + width]
            positions = [p // 16 for p in window]
            matrices: list[tuple[int, ...]] = []
            step = width // 2
            while step:
                sums = [sum(positions[j : j + step]) for j in range(0, width, step)]
                half = len(sums) // 2
                matrices.append(
                    tuple(a - b for a, b in product(sums[:half], sums[half:]))
                )
                step //= 2
            yield doc, tuple(p % 16 for p in window), tuple(matrices)


def reference(width: int) -> Iterator[tuple[int, ...]]:
    """Compare all pairs directly and recompute the partitions."""
    rows = list(entries(width))
    for depth in range(width.bit_length()):
        groups: dict[object, list[Entry]] = defaultdict(list)
        for row in rows:
            groups[(row[1], row[2][:depth])].append(row)
        for support in (2, 5, 20):
            kept = windows = pairs = immediate = delayed = delayed_pairs = 0
            for group in groups.values():
                if len({r[0] for r in group}) < support:
                    continue
                kept += 1
                windows += len(group)
                count = sum(a[0] != b[0] for a, b in combinations(group, 2))
                pairs += count
                if len({r[2][: depth + 1] for r in group}) > 1:
                    immediate += 1
                elif len({r[2] for r in group}) > 1:
                    delayed += 1
                    delayed_pairs += count
            yield (
                width,
                len(rows),
                2**depth,
                support,
                kept,
                windows,
                pairs,
                immediate,
                delayed,
                delayed_pairs,
            )


class CensusTest(unittest.TestCase):
    """Verify each reported statistic in the small census."""

    def test_census(self) -> None:
        """Build locally, then compare with an independent enumeration."""
        source = Path(__file__).with_name("count.cpp")
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / "count"
            subprocess.run(["g++", "-std=c++20", source, "-o", program], check=True)
            data = "".join(
                f"{doc} {len(row)} {' '.join(map(str, row))}\n"
                for doc, row in paragraphs()
            )
            result = subprocess.run(
                [program], input=data, capture_output=True, text=True, check=True
            )
        actual = [
            tuple(map(int, line.split())) for line in result.stdout.splitlines()[1:]
        ]
        expected = [line for width in (4, 8, 16) for line in reference(width)]
        self.assertEqual(actual, expected)
        self.assertTrue(any(line[3] == 20 and line[8] for line in actual))
