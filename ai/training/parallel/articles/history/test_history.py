"""Check source selection, transfer and evaluation on small symbolic examples."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import json
import unittest
from collections import Counter
from itertools import permutations
from typing import TYPE_CHECKING

from ai.training.parallel.articles.history.donor import donors
from ai.training.parallel.articles.history.run import Panel, predict
from ai.training.parallel.articles.history.score import labels
from ai.training.parallel.articles.history.select import best
from ai.training.parallel.articles.origins import END, eligible

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt


def row(source: str) -> Row:
    """Preserve exact symbol identity in the examples."""
    return tuple(source.split())


def sample(*lines: str) -> tuple[Prompt, dict[int, Row]]:
    """Treat the final row as just the visible prefix."""
    rows = list(map(row, lines))
    prompt = next(
        q
        for q in eligible("0", 0, rows, Counter())
        if q.key() == (len(rows) - 1, len(rows[-1]))
    )
    return prompt, dict(enumerate(rows[:-1]))


class History(unittest.TestCase):
    """Check predictions independently of the held-out articles."""

    def test_different_sources(self) -> None:
        """Two recurrences can override a closer literal ending under renaming."""
        for a, b, c, d in permutations("ABCD"):
            prompt, prior = sample(
                f"{a} took the trail leading to {a} .",
                f"{b} took the trail leading to {b} .",
                f"{c} took the trail leading to hills .",
                f"{d} took the trail leading to",
            )
            panel = predict(prompt, prior)
            self.assertEqual(panel.answers["single"], ("hills", ".", END))
            self.assertEqual(panel.answers["agreement"], (d, ".", END))
            self.assertEqual((panel.support, panel.distinct), (2, 2))
            self.assertEqual(best(donors(prompt, prior))[1], panel.answers["agreement"])
            self.assertEqual(Panel.restore(json.dumps(panel)), panel)

    def test_signed_interval(self) -> None:
        """Matching internal positions recover a word inside changing phrases."""
        prompt, prior = sample(
            "Red Hawk flew today and we saw Hawk near us .",
            "Blue Kite flew today and we saw Kite near us .",
            "Amber Crane flew today and we saw",
        )
        panel = predict(prompt, prior)
        self.assertEqual(panel.answers["single"][0], "Kite")
        self.assertEqual(panel.answers["agreement"], ("Crane", "near", "us", ".", END))
        self.assertNotEqual(panel.answers["rotate"], panel.answers["agreement"])
        self.assertEqual((panel.support, panel.distinct), (2, 2))
        self.assertIn(
            "varied-unseen",
            set(labels(prompt, panel, panel.answers["agreement"], prior, set())),
        )
        self.assertNotIn(
            "clear", set(labels(prompt, panel, panel.answers["agreement"], prior, {0}))
        )

    def test_suffix_takes_priority(self) -> None:
        """Lower suffix support does not outrank the strongest suffix."""
        prompt, prior = sample(
            "Ann took the blue path leading to Ann .",
            "Bob took the red path leading to Bob .",
            "Eve took the green path leading to hills .",
            "Joy took the green path leading to",
        )
        panel = predict(prompt, prior)
        self.assertEqual(panel.answers["agreement"], ("hills", ".", END))
        self.assertIn(("Joy", ".", END), panel.available)
        self.assertNotIn(("Joy", ".", END), panel.eligible)

    def test_one_ballot_per_row(self) -> None:
        """Repeated cuts and coincident transformations still count once."""
        prompt, prior = sample(
            "Ann took the path leading to Ann leading to Ann .",
            "Bob took the path leading to",
        )
        panel = predict(prompt, prior)
        self.assertEqual(panel.support, 1)
        self.assertEqual(
            panel.answers["agreement"], ("Bob", "leading", "to", "Bob", ".", END)
        )
        with self.assertRaises(ValueError):
            donors(prompt, {**prior, prompt.row: ("future",)})
        with self.assertRaises(ValueError):
            donors(prompt, {**prior, prompt.row - 17: ("distant",)})

    def test_end_and_expansion(self) -> None:
        """Limit after replacing whole intervals, including End only once."""
        prompt, prior = sample(
            "Ann took the path leading to Ann near the high green trees .",
            "Blue Bird took the path leading to",
        )
        panel = predict(prompt, prior)
        self.assertEqual(
            panel.answers["agreement"], row("Blue Bird near the high green")
        )
        self.assertNotIn(END, panel.answers["agreement"])

    def test_hidden_endings(self) -> None:
        """Changing hidden text and later paragraphs leaves the proposal intact."""
        earlier = [
            row("Ann took the path leading to Ann ."),
            row("Joy took the path leading to Joy ."),
        ]
        start = row("Bob took the path leading to")
        choices = []
        for tail in [(), ("Bob",), row("Very different words .")]:
            rows = [*earlier, start + tail, tail + start]
            prompt = next(
                q
                for q in eligible("0", 0, rows, Counter())
                if q.key() == (len(earlier), len(start))
            )
            choices.append(predict(prompt, dict(enumerate(earlier))))
        self.assertEqual(len(choices), 3)
        self.assertTrue(all(p == choices[0] for p in choices))


if __name__ == "__main__":
    unittest.main()
