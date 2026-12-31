"""Check generation metrics with complete and truncated endings."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.
from __future__ import annotations

import unittest

from .run import Prompt, decode
from .score import Trial, describe, paired, prefix_correct


def example(gold: list[int], full: list[int], local: list[int]) -> Trial:
    """Make a pair of independent traces with the same visible opening."""
    return Trial(
        Prompt("d", 0, ("x",)),
        gold,
        alpha=True,
        replies={
            rule: decode(f"0 {rule} 0 0 " + " ".join(f"{i}:0,1,3" for i in words))
            for rule, words in [("all", full), ("three", local)]
        },
    )


class Scoring(unittest.TestCase):
    """Exercise every outcome of the reference stop decision."""

    def test_terminal(self) -> None:
        """Reward an early exact stop once, without supplying missing words."""
        a = example([2, 0], [2, 0], [2, 3, 0])
        b = example([2, 3, 0], [2, 0], [2, 3, 0])
        c = example([0], [2, 0], [0])
        d = example([2, 3, 0], [3, 2, 0], [4, 5, 0])
        trials = [a, b, c, d]
        self.assertEqual(prefix_correct(a, a.replies["all"]), 2)
        self.assertEqual(paired(trials, "all", "three", 6), [4, 1, 4, 1, 2, 0, 1, 0])
        details = describe(trials, "all")
        self.assertEqual(
            (details["early"], details["late"], details["exact_stop"]), (1, 1, 2)
        )
        self.assertEqual(details["new_six_hit"], 0)
        self.assertTrue(a.right("three", 1))
        self.assertFalse(a.right("three", 6))

    def test_prefix(self) -> None:
        """Distinguish six correct words from six with an early End."""
        text = [1, 2, 1, 2, 5, 6]
        a = example(text, text, [1, 2, 1, 2, 5, 0])
        info = describe([a], "all")
        self.assertEqual(
            (info["repeat"], info["prefix"], info["new_six_hit"]), (1, 6, 1)
        )
        self.assertEqual(paired([a], "all", "three", 6), [1, 1, 1, 1, 0, 1, 0, 0])
        self.assertEqual(paired([a], "all", "three", 2), [1, 1, 0, 0, 0, 0, 0, 1])
