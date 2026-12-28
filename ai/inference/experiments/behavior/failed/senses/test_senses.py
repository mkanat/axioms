"""Check contextual comparisons and deductions independently of the weights."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

from itertools import combinations
from unittest import TestCase

import torch
from ai.inference.experiments.behavior.failed.senses.context import cases, evaluate
from ai.inference.experiments.behavior.failed.senses.coordinate import (
    perfect_partitions,
    score,
)
from ai.inference.experiments.behavior.failed.senses.triple import deductions


class TestSenses(TestCase):
    """Validate the scoring conventions and two kinds of withheld answers."""

    def test_choices(self) -> None:
        """Keeping both other choices fixed can change which answer is forced."""
        self.assertEqual(deductions(1.0, "bank", "bank"), "lender")
        self.assertEqual(deductions(-1.0, "bank", "bank"), "shore")
        self.assertEqual(deductions(1.0, "shore", "bank"), "inconsistent")

    def test_inputs(self) -> None:
        """Every word has eight original and sixteen distinct new occurrences."""
        old, new = cases(), cases("held_out.csv")
        self.assertEqual(len(old), 6)
        self.assertEqual(old.keys(), new.keys())
        for word, group in old.items():
            self.assertEqual(len(group), 8)
            self.assertEqual(len(new[word]), 16)
            self.assertEqual(len({p for _, p in group + new[word]}), 24)
            labels = {s for s, _ in group}
            self.assertEqual(len(labels), 2)
            for label in labels:
                self.assertEqual(sum(s == label for s, _ in group), 4)
                self.assertEqual(sum(s == label for s, _ in new[word]), 8)

    def test_projection(self) -> None:
        """Dropping the only separating coordinate changes every answer to a tie."""
        labels = ["a"] * 4 + ["b"] * 4
        table = torch.tensor([[int(s == "a"), 0] for s in labels], dtype=torch.float32)
        answer = score(table, labels, range(8))
        self.assertEqual((answer.count, answer.full), (96, 96))
        self.assertEqual(answer.one, [96, 0])
        self.assertEqual(answer.omitted, [0, 96])
        self.assertEqual(answer.changed, [96, 0])
        self.assertEqual(evaluate(table, labels), (96, 0, 96, 96))
        self.assertEqual(evaluate(table * 0, labels), (0, 96, 96, 0))

    def test_balanced_splits(self) -> None:
        """Compare the gap criterion with all 35 balanced labelings."""
        table = torch.tensor(
            [[i, i % 2, int(i < 4), 3 * int(i < 4), (i * i) % 7] for i in range(8)],
            dtype=torch.float32,
        )
        perfect = 0
        for rest in combinations(range(1, 8), 3):
            labels = ["a" if i == 0 or i in rest else "b" for i in range(8)]
            result = score(table, labels, range(8))
            perfect += max(result.one) == result.count
        self.assertEqual(perfect_partitions(table), perfect)
        self.assertEqual(perfect, 2)
