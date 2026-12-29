"""Cross-check disjoint word questions without the external word snapshot."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import product
from random import Random
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation import words

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row


class WordTests(TestCase):
    """Recover the exact set of answers on all two-link sign patterns."""

    def test_signed_paths(self) -> None:
        """Include strict chains, equality, opposed preferences and every member order."""
        for first, second in product((-1, 0, 1), repeat=2):
            facts: list[Row] = [(1, 0, 2, first), (2, 1, 3, second)]
            case = words._batch(  # ruff: ignore[private-member-access]
                facts,
                words._edges(facts),  # ruff: ignore[private-member-access]
                [((0, 1), (2, 3))] * 12,
                Random(311),  # ruff: ignore[suspicious-non-cryptographic-random-usage]
            )
            oracle = Linear(case.facts)
            models = [words.Disjoint(Search(facts)), words.Disjoint(Closure(facts))]
            for query, expected in zip(case.questions, case.reference, strict=True):
                self.assertEqual(oracle.answer(*query), expected)
                for model in models:
                    self.assertEqual(model.answer(*query), expected)
            p, x, y = (0, 2), (1, 2), (0, 3)
            result = oracle.answer(p, x, y)
            for a, b, c in product((p, p[::-1]), (x, x[::-1]), (y, y[::-1])):
                for model in models:
                    self.assertEqual(model.answer(a, b, c), result)

    def test_unrelated(self) -> None:
        """Four unrelated words allow either preference or a tie."""
        self.assertEqual(
            words.Disjoint(Search([])).answer((0, 2), (1, 2), (0, 3)), {-1, 0, 1}
        )

    def test_shape(self) -> None:
        """Reject questions outside the specialized form."""
        model = words.Disjoint(Search([]))
        with self.assertRaises(ValueError):
            model.answer(0, (1, 2), (0, 3))
        with self.assertRaises(ValueError):
            model.answer((0, 1), (1, 2), (2, 3))
        with self.assertRaises(ValueError):
            model.answer((0, 1), (1, 2), (3, 4))
