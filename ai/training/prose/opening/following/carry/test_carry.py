# ruff: file-ignore[pytest-unittest-assertion]
"""Check repeat placement and voting with and without a change of width."""

from __future__ import annotations

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from ai.training.prose.opening.following.carry.write import (
    Votes,
    markers,
    offset,
    place,
    read,
)
from ai.training.prose.opening.following.replay import moving
from ai.training.prose.opening.ledger import DATA


class Repeated(TestCase):
    """Supply training tails without looking up any target text."""

    def test_first(self) -> None:
        """Match every first substitution on short binary inputs."""
        for n in range(9):
            for tail in product((1, 2), repeat=n):
                for y in ((2,), (1, 2), (1, 1, 1)):
                    for width in (1, 3, 5):
                        v = markers(y, tail, width, repeat=False)
                        self.assertEqual((offset(v), v), moving(y, tail, width))

    def test_next(self) -> None:
        """Replace complete, nonoverlapping training Collections in reading order."""
        repeated = markers((1, 1), (1, 1, 1), 1, repeat=True)
        self.assertEqual(repeated, (-1, 1, 0))
        long = (1, 2, 3, 4, 5)
        self.assertEqual(markers(long, long * 6, 1, repeat=True), (-1,) * 6)
        self.assertEqual(markers(long, long * 6, 1, repeat=False), (-1, 1, 2, 3, 4, 5))
        answer = markers((1,), (1, 3, 1), 3, repeat=True)
        self.assertEqual(place(answer, (4, 5, 6)), (4, 5, 6, 3, 4, 5))

    def test_early(self) -> None:
        """A repeated second role can win despite losing the literal vote."""
        v = Votes(2)
        fixed = (1, 2, 3, 4, 5, 6)
        v.add(100, (11,), fixed)
        v.add(101, (12,), fixed)
        for i, y in enumerate(((13,), (14, 15), (16, 17, 18)), 102):
            v.add(i, y, (7, *y, 8, 9, 10))
        p = (20, 21, 22, 23, 24, 25, 26)
        r = v.select(0, p, fixed)
        self.assertEqual(r.result.votes, 3)
        self.assertEqual(r.result.origin, 102)
        self.assertEqual(r.result.literal_origin, 100)
        self.assertEqual(r.result.h, 1)
        self.assertEqual(r.replies["carry"], (7, 20, 21, 8, 9, 10))
        self.assertEqual(r.replies["shift"], (7, 21, 22, 8, 9, 10))
        self.assertEqual(r.replies["late"], fixed)
        self.assertEqual(r.replies["early"], fixed)
        with TemporaryDirectory(dir=DATA if DATA.exists() else None) as temporary:
            path = Path(temporary) / "example"
            path.write_bytes(r.pack())
            self.assertEqual(list(read(path)), [r])

    def test_tie(self) -> None:
        """Keep an earlier End and break a tie by first supporter order."""
        v = Votes(1)
        v.add(11, (31, 32), (31, 32, 5))
        v.add(12, (33,), ())
        r = v.select(18, (20, 21), (31, 32, 5, 0))
        self.assertEqual(r.result.tie, 1)
        self.assertEqual(r.replies["carry"], (20, 5, 0))
        self.assertEqual(r.replies["shift"], (21, 5, 0))
