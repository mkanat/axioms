"""Small independent checks for titles, Collections, reversals and scoring."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus, align, name, propose, uses
from ai.training.definitions.study import hits


class Definitions(unittest.TestCase):
    """Retain article and position information even for repeated titles."""

    def test_title(self) -> None:
        """A title ending in a parenthesized sense can have a common Mass."""
        self.assertEqual(name("Lamb ( island )"), "lamb")
        self.assertEqual(name("Lamb"), "lamb")
        self.assertEqual(name("Extra ( label ) here"), "")
        self.assertEqual(name("One two three four five"), "")

    def test_alignment(self) -> None:
        """Only the cue supplies a zero, and indices before Start are unavailable."""
        self.assertEqual(align([1, 2, 3], {2}, [2, 3, 1]), (2, 1))
        self.assertEqual(align([1, 2, 3], {2}, [3, 2, 1]), (1, 3))
        self.assertEqual(align([1, 2, 3], {2}, [3, 1]), (0, 0))
        self.assertEqual(align([2, 1, 2], {2}, [2, 1, 2]), (3, 3))

    def test_link(self) -> None:
        """Use one row in each direction and keep the longer Collection intact."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [
                "Ada says red copper glows .",
                "Bea says blue silver shines .",
                "Copper was discovered by Ada .",
                "The sign says red copper glows .",
            ]
            path = root / "train.txt"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            titles = root / "train.titles"
            titles.write_text(
                "Ada\nBea\nCopper\nLong Article About Red Copper\n", encoding="utf-8"
            )
            build(path, root / "index")
            corpus = Corpus(root)
            self.assertEqual(uses(corpus.table, "says red copper glows"), 2)
            self.assertEqual(uses(corpus.table, "ada says red copper"), 1)
            self.assertEqual(uses(corpus.table, "red copper glows bea"), 0)
            result = propose(corpus, "RED copper glows")
            self.assertEqual(result.answers["combined"], ["ada"])
            self.assertEqual(result.reverse["ada"], [(4, 2)])
            self.assertEqual(result.rows[0].reverse_count, 1)
            self.assertNotIn("combined", propose(corpus, "unknown").answers)
            titles.write_text("Missing rows\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                Corpus(root)

    def test_reference(self) -> None:
        """Count a whole answer at a boundary before any extra free text."""
        self.assertEqual(hits(["the city ."], "the city", "close"), 1)
        self.assertEqual(hits(["the cityscape"], "the city", "close"), 0)
        self.assertEqual(hits(["the city walls", "the city"], "the city", "signed"), 2)
        self.assertEqual(hits([], "none", "signed"), 0)
