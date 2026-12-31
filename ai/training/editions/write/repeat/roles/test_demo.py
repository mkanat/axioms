# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the inputs to a single repeated-word request without a corpus."""

from __future__ import annotations

import unittest

from ai.training.editions.write.repeat.cases import split_words
from ai.training.editions.write.repeat.roles.demo import question


class PromptTests(unittest.TestCase):
    """A new request supplies the first change and no later target words."""

    def test_cut(self) -> None:
        """Read the complete source while keeping the later target outside the opening."""
        x = split_words("Here you turn around before you set out.")
        a = question(x, "you", "thou", early=False)
        self.assertEqual(a.x, x)
        self.assertEqual((a.i, a.j, a.prior, a.begin), (1, 5, 1, 5))
        self.assertEqual(a.prefix, ("here", "thou", "turn", "around", "before"))
        b = question(x, "you", "ye", early=True)
        self.assertEqual(b.x, x)
        self.assertEqual(b.prefix, ("here", "ye", "turn", "around"))
        self.assertEqual(b.begin, 4)

    def test_any_repeated_word(self) -> None:
        """Do not assume the word or the location of the occurrence."""
        x = split_words("Count the coins twice, then count the coins.")
        a = question(x, "coins", "pieces", early=False)
        self.assertEqual(
            a.prefix, ("count", "the", "pieces", "twice", ",", "then", "count", "the")
        )
        self.assertEqual((a.prior, a.j), (2, 8))

    def test_invalid_change(self) -> None:
        """Require a single different lexical form in the earlier position."""
        x = split_words("Look back and look ahead.")
        for form in ("look", "", "!", "pay attention"):
            with self.subTest(form=form), self.assertRaises(ValueError):
                question(x, "look", form, early=True)

    def test_missing_repeat(self) -> None:
        """Use the same separation criterion as for the main requests."""
        x = split_words("Go, go.")
        for word in ("go", "stop", ","):
            with self.subTest(word=word), self.assertRaises(ValueError):
                question(x, word, "leave", early=True)
