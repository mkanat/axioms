"""Exercise interval readings independently of the development corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # stdlib

from __future__ import annotations

import json
import unittest
from itertools import product

from ai.training.revisions.locations.construct import write as original
from ai.training.revisions.locations.construct.text import oracle, write

type Row = tuple[int, ...]


def render(x: Row, y: Row, rejected: set[int] | None = None) -> dict[str, Row]:
    """Exercise the same interchange format as the unlabeled writer."""
    proposal = write.predict(x, y, original.predict(x, y), rejected or set())
    parsed = write.read(json.dumps(proposal))
    if proposal != parsed:
        raise ValueError("Different records")
    return {
        name: original.construct(y, insertions)
        for name, insertions in parsed.choices().items()
    }


class TextTests(unittest.TestCase):
    """Check all short binary or ternary readings and the key ways they can diverge."""

    def test_complete_enumeration(self) -> None:
        """Compare to independent enumeration of every ordered path on short inputs."""
        for alphabet, size in [((1, 2), 5), ((2, 11, 3), 3)]:
            rows = [row for n in range(size + 1) for row in product(alphabet, repeat=n)]
            for x, y in product(rows, repeat=2):
                observed = render(x, y)
                expected = oracle.oracle(x, y)
                self.assertEqual({k: observed[k] for k in expected}, expected, (x, y))
                opposite = render(x[::-1], y[::-1])
                for name in ("gap", "text", "whole", "embedded", "ends"):
                    self.assertEqual(observed[name], opposite[name][::-1], (x, y, name))

    def test_repeat(self) -> None:
        """Recover the uniquely supported wording despite two possible positions."""
        outcome = render((1, 1), (1,))
        self.assertEqual(outcome["text"], (1, 1))
        self.assertEqual(outcome["gap"], (1,))
        after = render((1, 1), (1,), {1})
        self.assertEqual(after["text"], (1, 1))
        self.assertEqual(after["train_text"], (1,))

    def test_lengths(self) -> None:
        """A fixed number of insertions need not fix the resulting words."""
        outcome = render((1, 2), (2, 1))
        self.assertNotEqual(outcome["count"], outcome["text"])

    def test_two_choices(self) -> None:
        """The two chosen extremes need not expose every disagreement."""
        outcome = render((1, 1, 2), (1, 2, 2))
        self.assertNotEqual(outcome["ends"], outcome["text"])

    def test_local(self) -> None:
        """A disagreement elsewhere does not alter a locally certain text."""
        outcome = render((1, 1, 2, 3, 4), (1, 2, 4, 3))
        self.assertEqual(outcome["text"], (1, 1, 2, 4, 3))
        self.assertEqual(outcome["whole"], (1, 2, 4, 3))

    def test_unembedded(self) -> None:
        """Two different parts of the earlier paragraph can supply the same words."""
        x = (1, 2, 2, 3, 4, 5, 1, 2, 2, 3)
        y = (6, 5, 1, 2, 3, 4, 7)
        outcome = render(x, y)
        self.assertEqual(outcome["text"], (6, 5, 1, 2, 2, 3, 4, 7))
        self.assertEqual(outcome["embedded"], y)
        expected = oracle.oracle(x, y)
        self.assertEqual({k: outcome[k] for k in expected}, expected)
