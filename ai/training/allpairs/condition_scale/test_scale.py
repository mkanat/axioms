"""Check the complete response against literal subset enumeration."""

from __future__ import annotations

import random
import subprocess
import unittest
from array import array
from typing import TYPE_CHECKING, override

from ai.training.allpairs.condition.reference import Matrix
from ai.training.allpairs.condition.score import parse

from .prepare import TMP
from .run import compile_engine

if TYPE_CHECKING:
    from ai.training.allpairs.condition.reference import Corpus, Label


class EngineTest(unittest.TestCase):
    """Use signed IDs with distinct absolute values, as in preparation."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the scaled query engine."""
        compile_engine()

    def compare(self, rows: Corpus, queries: list[list[Label]]) -> None:
        """Exercise every reported field, including path and pooled counts."""
        path = TMP / "toy"
        with path.open("wb") as out:
            for doc, row in rows:
                array("i", [doc, len(row), *row]).tofile(out)
        top = Matrix.top(rows)
        lines = [
            " ".join(map(str, [i, *(x for pair in q for x in pair)]))
            for i, q in enumerate(queries)
        ]
        result = subprocess.run(
            [TMP / "scale", path, str(sum(len(row) for _, row in rows)), "20"],
            input="\n".join(lines),
            capture_output=True,
            text=True,
            check=True,
        )
        for i, (q, line) in enumerate(
            zip(queries, result.stdout.splitlines(), strict=True)
        ):
            self.assertEqual(top.answer(i, q), parse(line))  # ruff: ignore[pytest-unittest-assertion]

    def test_mixed(self) -> None:
        """Sparse high document IDs, punctuation, unknowns and repeated clues."""
        rng = random.Random(603)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        vocab = [1, 2, 3, 4, -5, -6]
        rows = [
            (i // 2 * 1000, rng.choices(vocab, k=rng.randint(2, 14))) for i in range(20)
        ]
        offsets = [-1, 1, -2, 2, -3, 3, -4, 4]
        self.compare(
            rows,
            [
                [(d, rng.choice([*vocab, 0, 24])) for d in offsets[: rng.randint(1, 8)]]
                for _ in range(40)
            ],
        )

    def test_tiles(self) -> None:
        """A tile boundary may fall in the middle of a paragraph."""
        rows = [
            (1, [-4] * 16370 + [2, 1, -4, 1, 2, -4, 2, 1, 2]),
            (2, [1, 2, 1]),
            (3, [1, 2, 1]),
        ]
        self.compare(
            rows, [[(-1, 1), (1, 1)], [(1, 0)], [(-1, 2), (1, 2), (-2, -4), (2, -4)]]
        )

    def test_width(self) -> None:
        """All 65,535 nonempty subsets collapse to a single state."""
        row = [-3] * 8 + [1] + [-3] * 8
        self.compare(
            [(1, row), (700, row)], [[(d, -3) for i in range(1, 9) for d in (-i, i)]]
        )
