"""Exercise row reuse, cycles, incompatible observations and exposure controls."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.
from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.reciprocity.align import Matrix

from . import run
from .proofs import graph, index, partial, separate, sides, walks
from .run import Panel, Scores

SEED = ("f a g", "f b g", "h a i", "h b i")
STEP = ("l t r", "l u r", "a t z", "b u z")
BACK = ("t a q", "u b q")
KEY = ("t", "u")


class EvidenceTest(unittest.TestCase):
    """Small matrices with known provenance."""

    def test_reuse(self) -> None:
        """Withhold one observation and the unsupported cycle disappears."""
        rows = SEED + STEP + BACK
        shared, edges = graph(Matrix(rows))
        layers = walks(shared, edges)
        self.assertEqual([len(layer) for layer in layers], [1, 2, 2, 2])
        self.assertEqual([layer.total() for layer in layers], [1, 2, 3, 4])
        self.assertEqual(graph(Matrix(rows * 10)), (shared, edges))
        reduced, cycle = graph(Matrix(rows[1:]))
        self.assertIn(KEY, cycle)
        self.assertFalse(walks(reduced, cycle)[-1])

    def test_positions(self) -> None:
        """Deduplicating by position and by document answer different questions."""
        rows = SEED + STEP
        m = Matrix(rows)
        shared, edges = graph(m)
        positions = index(((str(i), line) for i, line in enumerate(rows)), m)
        proofs, counts = separate(shared, edges, positions)
        self.assertEqual([p.row for p in proofs[KEY]], list(range(8)))
        self.assertEqual(counts[KEY], 1)
        self.assertEqual(partial(sides(positions), KEY, ("l", "r")), (1, 1))
        same = index((("doc", line) for line in rows), m)
        self.assertFalse(separate(shared, edges, same)[0])

    def test_conflict(self) -> None:
        """A new sixth occupant invalidates a formerly narrow shared frame."""
        five = SEED + STEP + ("l p r", "l q r", "l v r")
        self.assertIn(KEY, walks(*graph(Matrix(five)))[-1])
        self.assertNotIn(KEY, walks(*graph(Matrix((*five, "l . r"))))[-1])

    def test_paired(self) -> None:
        """Compare changed decisions on identical opportunities."""
        x, y = ("f", "x", "g"), ("f", "y", "g")
        panel = Panel()
        panel.add(
            [(x, Scores(1, 1, 1, 1, 1, 1, 1)), (y, Scores(2, 2, 2, 0, 0, 0, 0))],
            Counter({x: 2, y: 1}),
        )
        self.assertEqual(panel.results["separate"]["wins"], 1)
        self.assertEqual(panel.results["fixed"]["one"], 1)
        self.assertEqual(panel.results["fixed"]["two"], 0)

    def test_offers(self) -> None:
        """An offer can supply a frame but never a known filling."""
        m = Matrix(["A x g", "A u g", "A v g", "A t g"])
        score = Scores(1, 1, 1, 1, 1, 1, 1)
        candidates = {(x, "y"): score for x in ("t", "u", "v", "x")}
        report: run.Report = {}
        with TemporaryDirectory() as name, patch.object(run, "BROWN", Path(name)):
            Path(name, "dev.txt").write_text("A y d\nA y d\n", encoding="utf-8")
            Path(name, "test.txt").write_text("a x d\n", encoding="utf-8")
            choices = list(run.groups(m, candidates, report))
        self.assertEqual(len(choices), 1)
        self.assertEqual(
            {t for t, _ in choices[0]}, {("a", x, "d") for x in ("t", "u", "v")}
        )
        self.assertEqual(report["offers"], 2)

    def test_two_books(self) -> None:
        """Repetition in one book or beyond the prefix cannot confirm a target."""
        with TemporaryDirectory() as name, patch.object(run, "ROOT", Path(name)):
            pg = Path(name, "pg19")
            pg.mkdir()
            (pg / "train.ids").write_text(
                "0\n" + "".join(f"{i}\n" for i in range(1219))
            )
            (pg / "train.txt").write_text(
                "a x d\na x d\n" + "b c e\n" * 1217 + "a x d\n"
            )
            hits, tokens = run.check({("a", "x", "d"), ("b", "c", "e")})
        self.assertEqual(tokens, 3 * 1219)
        self.assertEqual(hits[("a", "x", "d")], 1)
        self.assertEqual(hits[("b", "c", "e")], 1217)
