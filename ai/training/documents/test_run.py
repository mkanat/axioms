"""Check exact alignments by hand on three short documents."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from fractions import Fraction

from ai.training.documents import run

SAMPLE = [
    [["a", "p", "q"], ["r", "a"]],
    [["b", "p", "q"], ["r", "c"]],
    [["d", "q", "p"]],
]
WORDS = ["a", "b", "c", "d"]


class DocumentTests(unittest.TestCase):
    """Verify unit boundaries, signed displacements, projections and controls."""

    def test_whole(self) -> None:
        """Two occurrences of a yield both +3 and -1 relative to p."""
        index, length = run.index_units(SAMPLE, set(WORDS), "document")
        even, odd = run.align(index, "a", WORDS)
        self.assertEqual(even.keys(), {"p", "q", "r"})
        self.assertEqual(even["p"], (1 << (length + 3)) | (1 << (length - 1)))
        self.assertEqual(odd, {})
        pairs = run.compare(index, WORDS, run.bands(length))
        # b matches three of six cells, all in the other document half.
        pair = pairs[(0, 1)]
        self.assertEqual(pair["all"], Fraction(1, 2))
        self.assertEqual(pair["same-all"], 0)
        self.assertEqual(pair["cross-all"], Fraction(1, 2))
        self.assertEqual(pair["presence"], 0)
        self.assertEqual(pairs[(0, 3)]["origins"], Fraction(2, 3))
        self.assertEqual(pairs[(0, 3)]["witness"], 0)

    def test_boundaries(self) -> None:
        """Sentence positions retain zero. A sentence as a unit forbids crossing."""
        index, length = run.index_units(SAMPLE, set(WORDS), "steps")
        masks = run.bands(length)
        masks["zero"] = 1 << length
        pair = run.compare(index, WORDS, masks)[(0, 1)]
        self.assertEqual(pair["zero"], Fraction(2, 3))
        self.assertEqual(pair["1-4"], Fraction(1, 3))
        index, length = run.index_units(SAMPLE, set(WORDS), "sentence")
        pairs = run.compare(index, WORDS, run.bands(length))
        self.assertEqual(pairs[(0, 1)]["all"], Fraction(2, 3))
        verdicts = run.decisions(pairs[(0, 1)], pairs[(0, 3)], missing=True)
        self.assertEqual(set(verdicts.values()), {0})

    def test_bands(self) -> None:
        """All nonzero signed offsets belong to exactly one range."""
        for length in (1, 4, 5, 17, 65, 180, 257, 2587):
            masks = run.bands(length)
            full = (1 << (2 * length)) - 2 - (1 << length)
            self.assertEqual(sum(masks.values()), full)
            self.assertEqual(sum(m.bit_count() for m in masks.values()), 2 * length - 2)

    def test_controls(self) -> None:
        """Shuffle without changing the template or frequencies."""
        for mode in ("inside", "move", "global", "line"):
            shuffled = run.shuffled(SAMPLE, mode, 3)
            self.assertEqual(
                [[len(line) for line in doc] for doc in SAMPLE],
                [[len(line) for line in doc] for doc in shuffled],
            )
            self.assertEqual(
                sorted(w for doc in SAMPLE for line in doc for w in line),
                sorted(w for doc in shuffled for line in doc for w in line),
            )
            if mode == "inside":
                for doc, other in zip(SAMPLE, shuffled, strict=True):
                    self.assertEqual(
                        sorted(w for line in doc for w in line),
                        sorted(w for line in other for w in line),
                    )
            if mode == "line":
                self.assertEqual(
                    [sorted(line) for doc in SAMPLE for line in doc],
                    [sorted(line) for doc in shuffled for line in doc],
                )
            if mode == "move":
                self.assertEqual(
                    sorted(line for doc in SAMPLE for line in doc),
                    sorted(line for doc in shuffled for line in doc),
                )

    def test_matched(self) -> None:
        """The two one-use samples of a have unions of size 3 and 4 with b."""
        source = [[["a", "p", "b", "p"]], [["a", "q", "q", "c", "d"]]]
        questions = run.matched(source, [("kind", WORDS)])
        _, _, missing, trio, target, foil = next(questions)
        self.assertEqual(trio, (0, 1, 2))
        self.assertEqual(target["presence"], Fraction(1, 3))
        self.assertEqual(foil["presence"], Fraction(1, 3))
        self.assertEqual(target["1-4"], Fraction(1, 7))
        self.assertEqual(foil["1-4"], 0)
        self.assertEqual(
            run.decisions(target, foil, missing=missing),
            {"presence": 0, "1-4": 1, "agree": 0},
        )
