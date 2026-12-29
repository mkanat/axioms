"""Test the follow-up policies independently of the timing results."""

# ruff: file-ignore[pytest-unittest-assertion,private-member-access]  # Inspect the selected index.
from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.selection import batches, retain
from ai.inference.experiments.algorithms.selection.batch import batch

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query


class BatchTests(TestCase):
    """Use an independent solver or a complete constructed answer for each case."""

    def test_late_nesting(self) -> None:
        """Prepay for closure on a dense batch even if the first question is simple."""
        case = batches.generate(7937, n=20, count=4, kind="mixed")
        case.questions.sort(key=lambda q: isinstance(q[1], tuple))
        model = batch(case.facts, case.questions)
        oracle = Linear(case.facts)
        self.assertEqual(model.graph_index, "closure")
        self.assertEqual(
            list(starmap(model.answer, case.questions)),
            list(starmap(oracle.answer, case.questions)),
        )

    def test_graph_only_proves(self) -> None:
        """An omitted sum forces a preference between otherwise disconnected pairs."""
        facts: list[Decision] = [
            (0, 1, 2, -1),
            (0, 2, 3, -1),
            (0, 3, 4, 0),
            ((0, 5), 1, 2, 0),
        ]
        questions: list[Query] = [(0, 1, 4), (0, 4, 1), (5, 1, 2), (6, 1, 2)]
        model = retain.Retain(facts, len(questions), adaptive=True)
        for q, expected, route in zip(
            questions,
            ({-1}, {1}, {1}, {-1, 0, 1}),
            ("Partial graph", "Partial graph", "Linear", "Linear"),
            strict=True,
        ):
            self.assertEqual(model.answer(*q), expected)
            self.assertEqual(model.route, route)

    def test_thinned_order(self) -> None:
        """Preserve ties and open answers when missing most of an ordering."""
        for keep in (119, 110, 60):
            case = retain._thin(887, keep)
            model = batch(case.facts, case.questions)
            oracle = Linear(case.facts)
            self.assertEqual(
                list(starmap(model.answer, case.questions)),
                list(starmap(oracle.answer, case.questions)),
            )

    def test_partial_unbalanced(self) -> None:
        """Do not try to settle an unbalanced question by reachability."""
        facts: list[Decision] = [(0, 1, (0, 2), 0)]
        questions: list[Query] = [(1, 0, 2), (1, 2, 0)]
        model = batch(facts, questions)
        self.assertEqual(list(starmap(model.answer, questions)), [{-1, 0}, {0, 1}])
