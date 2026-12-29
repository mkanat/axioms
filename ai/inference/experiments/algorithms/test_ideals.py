"""Check the order-cut solver against literal enumeration of upward sets."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import product
from unittest import TestCase

from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.ideals import Ideals


class IdealsTests(TestCase):
    """Exercise both the rank shortcuts and the general cut test."""

    def test_all_subforests(self) -> None:
        """Try every subset and orientation of a tree on six distances.

        With (0,(1,2)) judging 3 and 4 the coefficients of the three
        distances to 3 are 2,1,1 and the coefficients to 4 are -2,-1,-1.
        Enumerate all 64 binary assignments, including both constant ones.
        A nonconstant upward step of either sign allows that sign. Both
        signs allow a tie. If all steps vanish, only a tie is possible.
        """
        steps = []
        for bits in product((0, 1), repeat=6):
            a, b, c, d, e, f = bits
            value = 2 * (a - d) + b + c - e - f
            if value:
                steps.append((bits, 1 if value > 0 else -1))
        # Each link connects two pairs with the same subject.
        links = [(0, 1), (0, 2), (0, 3), (1, 4), (2, 5)]
        questions = [(3, 0, 1), (3, 0, 2), (0, 3, 4), (1, 3, 4), (2, 3, 4)]
        for answers in product((-1, 0, 1, None), repeat=len(links)):
            allowed = steps
            facts = []
            for (u, v), question, sign in zip(links, questions, answers, strict=True):
                if sign is None:
                    continue
                facts.append((*question, sign))
                allowed = [
                    (bits, result)
                    for bits, result in allowed
                    if bits[u] - bits[v] in {0, sign}
                ]
            expected = {result for _, result in allowed}
            if len(expected) != 1:
                expected.add(0)
            for graph in (Closure(facts), Search(facts)):
                self.assertEqual(
                    Ideals(graph).answer((0, (1, 2)), 3, 4), expected, facts
                )

    def test_unbalanced(self) -> None:
        """Require balance even if the comparison graph is empty."""
        with self.assertRaisesRegex(ValueError, "unbalanced"):
            Ideals(Closure([])).answer(0, (0, 1), 2)
