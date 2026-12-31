# ruff: file-ignore[pytest-unittest-assertion]
"""Check overlap, exact horizon and complete earlier paragraphs."""

from __future__ import annotations

import unittest

from ai.training.prose.returns.checks.witnesses.novelty import previous, scopes


class Novelty(unittest.TestCase):
    """Distinguish the current visible opening from earlier paragraphs."""

    def test_complete(self) -> None:
        """Seeing six tokens exactly makes that sequence available from then on."""
        words = (1, 2, 3, 4, 5, 6)
        history = set()
        self.assertEqual(list(previous(words * 2, history)), [1, 1, 1, 1, 1, 3])
        self.assertEqual(list(previous((9, *words), history)), [5])
        self.assertIn("prompt_new", list(scopes(5)))
        self.assertNotIn("article_new", list(scopes(5)))

    def test_overlap(self) -> None:
        """An overlapping repeat can start visibly yet extend into the hidden text."""
        self.assertEqual(list(previous((7,) * 12, set())), [1, 1, 1, 1, 1, 3])
        self.assertEqual(list(previous((7,) * 11, {(7,) * 6})), [5, 5, 5, 5, 5])

    def test_article(self) -> None:
        """A paragraph of length six can be evidence despite having no eligible cut."""
        words = (3, 4, 5, 6, 7, 8)
        history = set()
        self.assertEqual(list(previous(words, history)), [])
        self.assertEqual(history, {words})
        self.assertEqual(list(previous(words * 2, history))[-1], 7)
        self.assertEqual(list(scopes(15)), ["new", "prompt_contains"])
        self.assertEqual(
            list(scopes(9)), ["new", "prompt_new", "clear_prompt_new", "article_new"]
        )
