"""Probe width overlaps, multiple witnesses and literal answers at a boundary."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index, build
from ai.training.recurrence.checks.donors import unaltered
from ai.training.recurrence.checks.limits import literal_support

MATERIAL = """P z z z t f h x y a b c d
P z z t f h x y a b c d
, z z t f h x y a b c d
P z z t f h x y a b c
d
"""


class TestDonors(unittest.TestCase):
    """Check the number of unaltered votes at fixed origins."""

    def test_width(self) -> None:
        """Require X, B and C to occupy different positions on one page."""
        with TemporaryDirectory() as path:
            root = Path(path)
            source = root / "train.txt"
            source.write_text(MATERIAL, encoding="utf-8")
            build(source, root / "index")
            index = Index(root / "index")

            def words(s: str) -> tuple[int, ...]:
                return tuple(index.encode(s.split()))

            answer = words("x y a b c d")
            short = {"w": "1", "b": "2", "c": "3"}
            self.assertEqual(literal_support(index, words("t f h") + answer), 3)
            # Only the first two donor pages can supply X. The first page
            # supplies two widths and the second supplies one.
            self.assertEqual(unaltered(index, words("P z z t f h"), answer, short), 3)
            self.assertEqual(unaltered(index, words("P z t t f h"), answer, short), 0)
            long = {**short, "b": "3"}
            self.assertEqual(unaltered(index, words("P z z z t f h"), answer, long), 1)
            self.assertEqual(
                unaltered(index, words("P z z t f h"), (10_000, *answer[1:]), short), 0
            )
