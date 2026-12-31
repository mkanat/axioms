"""Check the interactive example and the supplementary availability diagnostics."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Author, Screening, padded
from ai.training.parallel.articles.exposure import Access, visible
from ai.training.parallel.articles.origins import END, Prompt
from ai.training.parallel.articles.suggest import prompt, suggest


class Diagnostics(unittest.TestCase):
    """Make visibility, missing spellings and the prompt interface explicit."""

    def test_prompt(self) -> None:
        """Confirm that two actual visible replacements survive transfer."""
        result = suggest(
            "A road links Vale and Lakewood. Its endpoints are Vale and Lakewood.\n"
            "A road links Farley and Bayside. Its endpoints are"
        )
        self.assertEqual(result["agreement"], "Farley and Bayside . " + END)
        self.assertEqual(result["through_end"], result["agreement"])
        with self.assertRaises(ValueError):
            prompt("A first paragraph.\nThe second one is completely unrelated")

    def test_article_novelty(self) -> None:
        """Novelty checks all prior paragraphs while generation uses the last 16."""
        q = Prompt("1", 17, ("the", "last", "stop", "is"), 16, ("old",), ("road",))
        rows = (
            ("A", "new", "!", "STATION"),
            *([()] * 15),
            ("old", "road"),
            (*q.start, "New", "Station"),
        )
        a = Author(q, 0, rows, tuple(map(padded, rows)))
        unknown = Screening(
            set(), {}, {"new station": False, "last stop is new station": False}
        )
        self.assertEqual(unknown.novelty(a), (False, False))
        self.assertFalse(unknown.fresh(a))
        self.assertEqual(visible(a), set(q.start) | {"old", "road"})
        self.assertEqual(a.whole(), ("New", "Station", END))

    def test_unavailable(self) -> None:
        """Treat unseen case-folded words differently from new combinations."""
        state = Access({"vale", "bay"}, {"vale", "bay"}, {"vale"}, fresh=True)
        self.assertIn("unknown_training_visible_words", set(state.groups()))
        state.verify({"reuse", "agreement"})
        with self.assertRaises(ValueError):
            state.verify({"whole12"})
        missing = Access({"vale"}, {"bay"}, {"vale"}, fresh=False)
        self.assertIn("unknown_both", set(missing.groups()))
        with self.assertRaises(ValueError):
            missing.verify({"two"})
        self.assertEqual(
            lexical(("A", "B", "İ", "1990", "Straße", ".")), ("a", "b", "strasse")
        )


if __name__ == "__main__":
    unittest.main()
