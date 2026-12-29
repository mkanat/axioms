"""Cross-check inference for balanced Collection questions."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.matching import Participant


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


class MatchingTests(TestCase):
    """Cover exact answers including ties, rerouted flows and deep nesting."""

    def test_midpoint_judge(self) -> None:
        """Check all orders of AC, BC, AD and BD for (A,B) judging C and D.

        The sign of AC² + BC² - AD² - BD² determines the answer. Scores
        0,...,4 cover every weak ordering. Only the pattern +--+ or its
        negative can have gaps pulling in opposite directions. A single
        extra unit in the first or last gap realizes either preference.
        """
        questions = [(0, 2, 3), (1, 2, 3), (2, 0, 1), (3, 0, 1)]
        possible: dict[tuple[int, ...], set[int]] = {}
        for ac, bc, ad, bd in product(range(5), repeat=4):
            signs = (_sign(ac - ad), _sign(bc - bd), _sign(ac - bc), _sign(ad - bd))
            possible.setdefault(signs, set()).add(_sign(ac + bc - ad - bd))
        for signs, answers in possible.items():
            facts = [(*q, s) for q, s in zip(questions, signs, strict=True)]
            for graph in (Search(facts), Closure(facts)):
                self.assertEqual(Matching(graph).answer((0, 1), 2, 3), answers)

    def test_disjoint_pairs(self) -> None:
        """Reproduce the opening example of the matching paper."""
        facts = [(0, 1, 3, -1), (0, 2, 4, -1), (3, 4, 1, -1)]
        question = (0, (1, 2), (3, 4))
        self.assertEqual(Matching(Closure(facts)).answer(*question), {-1, 0, 1})
        facts.append((1, 3, 2, -1))
        self.assertEqual(Matching(Closure(facts)).answer(*question), {-1})

    def test_rerouting(self) -> None:
        """AC can go to AD or BD. BC needs AD, so AC must be rerouted."""
        facts = [
            (0, 2, 3, -1),
            (0, 2, 1, -1),
            (1, 0, 3, -1),
            (2, 1, 3, -1),
            (3, 2, 0, -1),
        ]
        self.assertEqual(Matching(Closure(facts)).answer((0, 1), 2, 3), {-1})

    def test_deep_nesting(self) -> None:
        """A preference with weight 2**-1200 outweighs every tie."""

        def nest(member: Participant) -> Participant:
            return 0, member

        subject: Participant = 1
        for _ in range(1200):
            subject = nest(subject)
        graph = Closure([(0, 2, 3, 0), (1, 2, 3, -1)])
        self.assertEqual(Matching(graph).answer(subject, 2, 3), {-1})

    def test_unbalanced(self) -> None:
        """A question with exactly two possible answers requires another test."""
        with self.assertRaisesRegex(ValueError, "unbalanced"):
            Matching(Closure([(2, 0, 1, 0)])).answer(0, (0, 1), 2)
