"""Check the rank reconstruction against raw paragraphs ordered independently."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import build
from ai.training.prose.overlap.replies.joint.mobility.equal.postings import (
    ADJACENT,
    LIMIT,
    Index,
    recompute,
    select,
    verify,
)
from ai.training.prose.overlap.replies.joint.mobility.equal.report import SHAPES
from ai.training.prose.overlap.replies.joint.mobility.equal.run import RECORD
from ai.training.prose.overlap.replies.joint.mobility.equal.test_equal import (
    direct,
    expected,
)
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS
from ai.training.prose.overlap.test_overlap import save

TRAINING: list[tuple[int, ...]] = [
    (1, 2, 3),
    (3, 3, 2, 1, 2, 3, 3, 2, 1, 2, 3),
    (3, 2, 3, 2, 3, 1, 2, 3, 1, 2, 3),
    (1, 2),
    (1, 2, 3, 1, 1, 1, 2, 2, 1, 3, 3),
]


def setup(folder: Path) -> None:
    """Create posting lists sorted by two preceding Masses, including duplicates."""
    rows = [*TRAINING, (1,) * (LIMIT + 3)]
    source = folder / "corpus"
    source.write_text(
        "".join(" ".join(map(str, row)) + "\n" for row in rows), encoding="utf-8"
    )
    with redirect_stdout(StringIO()):
        build(source, folder)


class Ordered(unittest.TestCase):
    """Verify rank checks, limits and the protection against incorrect records."""

    def test_pairs(self) -> None:
        """Include rare pairs, repeated positions and the adjacent posting cap."""
        table = direct([*TRAINING, (1,) * (LIMIT + 3)])
        with TemporaryDirectory() as temp:
            work = Path(temp)
            setup(work)
            with (
                (work / "counts").open("rb") as counts,
                (work / "positions").open("rb") as positions,
                (work / "text").open("rb") as text,
            ):
                index = Index(counts, positions, text)
                for y, c in product(range(1, 4), repeat=2):
                    windows = index.windows(y, c)
                    if (y, c) == (1, 1):
                        self.assertIsNone(windows)
                        continue
                    self.assertIsNotNone(windows)
                    for j in range(2, 6):
                        for x in range(1, 5):
                            self.assertEqual(
                                recompute(windows or [], x, j),
                                expected(table.get((y, c, 1, j), []), x),
                            )

    def test_records(self) -> None:
        """Exercise paired observations and duplicate proposals in ledger order."""
        table = direct(TRAINING)
        row = (1, 2, 3, 1, 2, 3)
        data = bytearray(RECORD.size * len(SHAPES))
        self.assertEqual(len(ADJACENT), 16)
        for i in ADJACENT:
            s = SHAPES[i]
            x, _ = PAIRS[s.pair]
            sites = expected(table[(2, 3, 1, s.new)], row[x])
            RECORD.pack_into(data, RECORD.size * i, *sites)
        with TemporaryDirectory() as temp:
            work = Path(temp)
            setup(work)
            save(work / "words", row * 2)
            (work / "sites").write_bytes(data * 2)
            self.assertEqual(len(list(select(work))), 1)
            with redirect_stdout(StringIO()):
                verify(work, work)
            damaged = data * 2
            damaged[ADJACENT[-1] * RECORD.size + 4] ^= 1
            (work / "sites").write_bytes(damaged)
            with self.assertRaises(ValueError):
                verify(work, work)


if __name__ == "__main__":
    unittest.main()
