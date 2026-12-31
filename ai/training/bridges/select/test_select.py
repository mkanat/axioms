"""Check exclusion, reciprocal comparisons, book boundaries and scoring."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from array import array
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ai.training.bridges.frames import Frame
from ai.training.bridges.select.predict import (
    Prediction,
    competition,
    contest,
    count_frames,
    load,
    neighbors,
    overlap,
    save,
)
from ai.training.bridges.select.score import cases, comparisons, mark, quota
from ai.training.bridges.sets import EDGES, Words


def toy() -> Prediction:
    """Use asymmetric endpoints with a new reading in the reverse direction."""
    return Prediction(
        0,
        0,
        1,
        1,
        33,
        2,
        3,
        2,
        5,
        2,
        1,
        Fraction(2, 9),
        Fraction(3, 8),
        Fraction(-11),
        Fraction(1, 2),
        Fraction(1, 3),
        Fraction(1, 6),
        Fraction(1, 7),
        Fraction(1, 7),
    )


class Selection(unittest.TestCase):
    """Run on tiny inputs with no corpus, PG index, or recorded judgments."""

    def test_other_occupants(self) -> None:
        """Remove the display from all counts, including the strongest rival."""
        words = ("dog", "fox", "cat", "pig")
        group = Words(words, 2, 0, 0, Fraction(1, 8))
        rows = [
            Frame(2, 0, (*words, "a")),
            Frame(0, 0, ("fox", "a")),
            Frame(2, 1, ("dog", "fox", "a")),
            Frame(2, 2, ("dog", "fox")),
        ]
        counts = count_frames([group], rows)
        self.assertEqual(counts.available["dog"], 2)
        self.assertEqual(counts.available["fox"], 3)
        self.assertEqual(contest(counts.shared, "dog", "fox"), (2, 2))
        self.assertEqual(contest(counts.narrow, "dog", "fox"), (1, 1))
        self.assertEqual(contest(counts.narrow, "cat", "pig"), (0, 0))
        with self.assertRaisesRegex(ValueError, "Lost a display"):
            count_frames([group], rows[1:])

    def test_gate(self) -> None:
        """Demand both comparisons and strictly more than half for majority."""
        pair = toy()
        self.assertTrue(pair.gates()["A+B"])
        self.assertTrue(pair.gates()["majority"])
        self.assertFalse(pair.gates()["A+reflected"])
        self.assertFalse(pair._replace(rival=3).gates()["A"])
        self.assertFalse(pair._replace(other=2).gates()["A"])
        self.assertFalse(pair._replace(available=6).gates()["majority"])
        self.assertFalse(pair._replace(challenger=pair.signed).gates()["A+B"])
        self.assertFalse(pair._replace(donor=-1).displayed())

    def test_boundaries(self) -> None:
        """Each word loses its own book and everything after the end of B."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "text"
            tokens = array("I", [0, 0, 1, 2, 0, 1, 0, 2, 1, 0, 2, 3, 0])
            path.write_bytes(tokens.tobytes())
            profiles = neighbors(path, [2, 5, 10], {1: 0, 2: 1})
            self.assertEqual(profiles[1], (Counter({0: 1, 2: 1}), Counter({0: 2})))
            self.assertEqual(profiles[2], (Counter({1: 1}), Counter({0: 1})))
            with self.assertRaisesRegex(ValueError, "mid-paragraph"):
                neighbors(path, [2, 5, 9], {1: 0})

    def test_signs(self) -> None:
        """Shared columns are signed, normalized by all occurrences and filtered."""
        a = Counter({1: 2}), Counter({2: 1, 3: 1})
        b = Counter({1: 1}), Counter({2: 1})
        self.assertEqual(overlap(a, b, set()), Fraction(3, 4))
        self.assertEqual(overlap(a, b, {1}), Fraction(1, 4))
        self.assertEqual(overlap(a, b, set(), reverse=True), 0)
        scores = dict.fromkeys(EDGES, Fraction(1, 5))
        scores[(2, 3)] = Fraction(1)
        scores[(1, 2)] = Fraction(3, 4)
        self.assertEqual(competition(scores, (0, 1)), (Fraction(1, 5), Fraction(3, 4)))

    def test_controls(self) -> None:
        """Split ties and preserve the actual narrow count distribution."""
        pair = toy()
        rows = [pair, pair._replace(narrow=3), pair._replace(narrow=3)]
        weights = comparisons(rows, rows[:2])
        self.assertEqual(weights["strata"], [1, Fraction(1, 2), Fraction(1, 2)])
        self.assertEqual(weights["narrow"], [0, 1, 1])
        self.assertTrue(all(sum(ws) == 2 for ws in weights.values()))
        self.assertEqual(quota([Fraction(1)], 0), [0])
        with self.assertRaisesRegex(ValueError, "budget"):
            quota([], 1)

    def test_grades(self) -> None:
        """Only the original double S decisions can pass further review."""
        yes = ("S", "S")
        no = ("S", "C")
        with self.assertRaisesRegex(ValueError, "skeptical"):
            mark(yes, yes)
        self.assertEqual(mark(yes, no, yes).exact, 0)
        self.assertEqual(mark(yes, yes, no).exact, 0)
        self.assertEqual(mark(no, yes, yes).exact, 1)
        self.assertEqual(mark(no, yes, yes).source, 0)
        self.assertEqual(mark(("O", "O")).opposed, 1)
        self.assertEqual(mark(("S", "X")).usable, 0)
        uses = {0: dict.fromkeys(EDGES, no)}
        uses[0][(0, 1)] = yes
        books = {0: {(1, 0): yes, (1, 2): no, (1, 3): no}}
        a, b = cases([toy()], uses, books, {0: {(1, 0): yes}})
        self.assertEqual((a[0].result.exact, len(a[0].others)), (1, 4))
        self.assertEqual((b[0].result.exact, len(b[0].others)), (1, 2))

    def test_freeze(self) -> None:
        """The persisted decisions are checked again before any evaluation."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.tsv"
            save(path, [toy()])
            self.assertEqual(load(path), [toy()])
            data = path.read_text(encoding="utf-8")
            path.write_text(data[:-2] + "1\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "changed"):
                load(path)
