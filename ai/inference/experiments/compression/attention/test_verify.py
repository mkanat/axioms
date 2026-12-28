"""Check attention score interpretation and deduction without loading Pythia."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.
from __future__ import annotations

from graphlib import CycleError
from itertools import combinations
from unittest import TestCase

import torch
from ai.inference.experiments.behavior.failed.judgments.analyze import rules
from ai.inference.experiments.behavior.failed.judgments.words import questions
from ai.inference.experiments.compression.attention.verify import (
    QUESTIONS,
    fallback,
    replay,
    stable,
)


class AttentionTests(TestCase):
    """Exercise order, ties, missing targets and a cross-anchor contradiction."""

    def test_order(self) -> None:
        """The second display reverses token identities, including on a tie."""
        scores = torch.zeros(len(QUESTIONS), 2, 2)
        scores[:4] = torch.tensor(
            [[[2, 1], [1, 2]], [[1, 2], [2, 1]], [[2, 1], [2, 1]], [[1, 2], [1, 2]]]
        )
        scores[(4, 0)] = torch.tensor([2, 1])
        choices, counts = stable(scores)
        self.assertEqual(choices, {QUESTIONS[0]: "dog", QUESTIONS[1]: "human"})
        self.assertEqual(counts, {"tie": len(QUESTIONS) - 4, "first": 1, "second": 1})
        self.assertEqual(fallback(choices, scores), "")

    def test_unstable_target(self) -> None:
        """Two stable premises can force a token where the head follows position."""
        scores = torch.tensor([[2, 1], [2, 1]]).repeat(len(QUESTIONS), 1, 1)
        scores[1] = torch.tensor([[2, 1], [1, 2]])
        scores[2] = torch.tensor([[1, 2], [2, 1]])
        observed, _ = stable(scores)
        self.assertEqual(replay(observed, local=True), (2, observed))
        complete = {**observed, QUESTIONS[0]: "dog"}
        self.assertEqual(replay(observed), (2, complete))
        self.assertEqual(fallback(complete, scores), "")
        scores[0] = torch.tensor([[2, 1], [1, 2]])
        self.assertEqual(fallback(complete, scores), "first")
        self.assertEqual(replay(complete), (2, complete))
        self.assertEqual(replay(complete, local=True), (3, complete))

    def test_four_words(self) -> None:
        """Layer 0 head 0 passes all four triangle checks but fails jointly."""
        words = ("apple", "orange", "desk", "moon")
        winners = (
            ("desk", "apple", "apple"),
            ("moon", "apple", "apple"),
            ("desk", "apple", "desk"),
            ("desk", "orange", "desk"),
        )
        answers = {}
        for face, result in zip(combinations(words, 3), winners, strict=True):
            self.assertTrue(all(rules(dict(zip(face, result, strict=True)))))
            answers.update(zip(questions(*face), result, strict=True))
        replay(answers, local=True)
        with self.assertRaises(CycleError):
            replay(answers)
