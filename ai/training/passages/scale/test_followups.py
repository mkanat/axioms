"""Check strength, changed continuations and the post-scoring cut selection."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.passages.scale.location import location
from ai.training.passages.scale.prepare import END, Row
from ai.training.passages.scale.sensitivity import interior, report
from ai.training.passages.scale.steps.conflicts import category
from ai.training.passages.scale.steps.write import witnesses
from ai.training.passages.scale.strength import Scores, restrict


class FollowupTest(unittest.TestCase):
    """Use isolated rows so the full corpora are unnecessary."""

    def test_boundaries(self) -> None:
        """The cut itself is between positions. Count the target on its right."""
        self.assertEqual(location(8, 15), "short")
        self.assertEqual(location(7, 16), "start")
        self.assertEqual(location(8, 16), "middle")
        self.assertEqual(location(9, 16), "finish")

    def test_strength(self) -> None:
        """Alignment strength alone decides which original prediction is used."""
        for train, agreement in [(2, -1), (0, 1), (-3, 2)]:
            self.assertEqual(restrict((2, 2), (2, 1), train, agreement), train)
            self.assertEqual(restrict((2, 1), (2, 1), train, agreement), agreement)
            self.assertEqual(restrict((2, 2), (3, 1), train, agreement), agreement)
        small, large = Scores(), Scores()
        small.add((0, 1, -1, -1))
        large.add((2, -1, -1, 2))
        large.add((1, 1, 1, 1))
        result = list(report({"a": small, "b": large}))
        self.assertEqual(
            result[1],
            ("document", 3, "2.000000", "66.666667", "16.666667", "37.500000", 1, 0, 1),
        )

    def test_interior(self) -> None:
        """Drop copied spans and keep different cuts and missing origins apart."""
        letters: list[str] = list("abcdefghijklmnop")
        rows = [
            Row(0, "d", letters, 8, 8),
            Row(1, "d", [*letters[:-1], "x"], 8, 7),
            Row(2, "d", [*letters[:7], ".", *letters[8:]], 8, 8),
            Row(3, "d", [*letters, "x"], None, 9),
        ]
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            text = root / "train.txt"
            text.write_text(" ".join(letters) + "\n", encoding="utf-8")
            build(text, root / "index")
            with patch(
                "ai.training.passages.scale.sensitivity.paragraphs", return_value=rows
            ):
                self.assertEqual(
                    interior(root, "test"),
                    {
                        (0, "blank"): False,
                        (0, "left"): False,
                        (0, "open"): False,
                        (1, "blank"): True,
                        (1, "left"): True,
                        (3, "open"): True,
                    },
                )

    def test_conflicts(self) -> None:
        """The same target can be possible after a pair and forced out by a triple."""
        choices: dict[tuple[str, ...], set[str]] = {
            ("a", "b"): {"x", END},
            ("c", "a", "b"): {"x"},
        }
        words = ["c", "a", "b", END]
        self.assertEqual(category(words, 3, 2, choices), "repeat")
        self.assertEqual(category(words, 3, 3, choices), "changed")
        self.assertEqual(category(words, 2, 3, choices), "none")

    def test_witnesses(self) -> None:
        """Print the longer training witness or the local witness on a tie."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            text = root / "train.txt"
            text.write_text("a b c d\n", encoding="utf-8")
            build(text, root / "index")
            index = Index(root / "index")
            local = {4: ["b", "c", "d", END]}
            self.assertIn(
                "training row 0", witnesses(index, local, ("a", "b", "c"), "d")
            )
            self.assertIn(
                "document row 4", witnesses(index, local, ("b", "c", "d"), END)
            )
