"""Check that the interactive prompt goes through the same boundary as the writer."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest

from ai.training.initials.expand.ask import prompt
from ai.training.initials.expand.context import LIMIT, Prompt


class TestAsk(unittest.TestCase):
    """Provide only a passage up to the new Mass."""

    def test_prompt(self) -> None:
        """The opening mark requests display formatting only."""
        text = "From Rome.\nIn May, AFL"
        expected = Prompt("AFL", ("from", "rome", ".", "in", "may", ","), 3)
        self.assertEqual(prompt(text), (expected, False))
        self.assertEqual(prompt(text + " ("), (expected, True))
        self.assertEqual(prompt("AFL("), (Prompt("AFL", (), 0), True))

    def test_width(self) -> None:
        """Exclude earlier paragraphs from local offsets."""
        q, _ = prompt("there " * 120 + "\nhere AFL")
        self.assertEqual(len(q.before), LIMIT)
        self.assertEqual(q.local(8), ("here",))
        self.assertEqual(q.before[0], "there")

    def test_boundary(self) -> None:
        """Reject a closing parenthesis, lowercase abbreviation or empty input."""
        for text in ("", "(", "ignored (", "Now Afl", "AB )"):
            with self.assertRaises(ValueError):
                prompt(text)


if __name__ == "__main__":
    unittest.main()
