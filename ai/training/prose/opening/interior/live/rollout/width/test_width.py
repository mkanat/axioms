"""Verify the two loss positions and the unobserved lower-vote case."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library only.

from __future__ import annotations

import tempfile
import unittest
from itertools import product
from pathlib import Path

from ai.training.prose.opening.interior.live.rollout.width.report import (
    History,
    relative,
)
from ai.training.prose.opening.interior.live.rollout.width.run import (
    Branch,
    TrialRow,
    classify,
    read,
)
from ai.training.prose.opening.interior.mutual.ledger import MISSING, Literal

type Words = tuple[int, ...]
TRAIN = ((1, 2, 3, 4, 5, 6), (1, 2, 1, 2, 3, 1), (1, 2, 3, 1, 2, 3), (1, 2, 4, 1, 2, 2))


def occurs(words: Words) -> bool:
    """Require a single contiguous passage without crossing boundaries."""
    return any(
        row[i : i + len(words)] == words for row in TRAIN for i in range(len(row))
    )


def width(words: Words) -> int:
    """Measure the longest supported suffix by direct enumeration."""
    return max((n for n in range(1, len(words) + 1) if occurs(words[-n:])), default=0)


class Test(unittest.TestCase):
    """Require every predicted loss to agree with the actual training rows."""

    def test_paths(self) -> None:
        """Check every two-token visible input and three-token answer over four spellings."""
        for example in product((1, 2, 3, 4), repeat=5):
            visible = example[:2]
            answer = example[2:]
            sizes = tuple(width(example[:i]) for i in range(2, 6))
            suffix = visible[-sizes[0] :]
            h = History(page=1, clear=True, n=3, answer=answer, widths=sizes)
            first = next((j for j in range(1, 4) if not occurs(suffix + answer[:j])), 0)
            new = next((j for j in range(1, 4) if not occurs(answer[:j])), 0)
            self.assertEqual(h.first(novel=False), first)
            self.assertEqual(h.first(novel=True), new)
            if new:
                self.assertTrue(0 < first <= new)

    def test_timing(self) -> None:
        """Keep a shorter context, lose all context, then give up the answer's first token."""
        h = History(
            page=0,
            clear=False,
            n=6,
            answer=(1, 2, 3, 4, 5, 6),
            widths=(5, 6, 7, 5, 4, 4, 5),
        )
        self.assertEqual(
            [h.status(j) for j in range(2, 6)], ["kept", "shorter", "alone", "unseen"]
        )
        self.assertEqual(relative(h.first(novel=False), 2), "at")
        self.assertEqual(relative(h.first(novel=True), 2), "later")

    def test_leaders(self) -> None:
        """A lower-ranked literal can still supply the first disputed word."""
        g = (4, 6, 5, 1, 1, 1)
        a = Literal(7, 20, (4, 6, 3, 9, 9, 9))
        b = Literal(9, MISSING, g)
        self.assertEqual(classify([a, b], g, 2, g, exhaustive=True), (0, 3))
        self.assertEqual(classify([a], g, 2, g, exhaustive=False), (1, 3))
        self.assertEqual(classify([a], g, 2, a.words, exhaustive=True), (2, 3))
        self.assertEqual(classify([a], g, 2, a.words, exhaustive=False), (3, 3))
        with self.assertRaises(ValueError):
            classify([a], g, 2, g, exhaustive=True)
        with self.assertRaises(ValueError):
            classify([a, b._replace(outside=10)], g, 2, g, exhaustive=True)

    def test_record(self) -> None:
        """Check both observed branches and the position of the returning word."""
        x = Branch(1, 0, 1, 5, (4, 3, 2, 1, 1, 1))
        y = Branch(2, 3, 2, 4, (3, 1, 4, 1, 5, 9))
        q = TrialRow(17, 1, 5, 2, 3, x, y)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "check"
            path.write_bytes(q.encode())
            self.assertEqual(list(read(path)), [q])
        self.assertTrue(x.returning(2))
        self.assertFalse(x.returning(1))
        self.assertFalse(y.returning(2))


if __name__ == "__main__":
    unittest.main()
