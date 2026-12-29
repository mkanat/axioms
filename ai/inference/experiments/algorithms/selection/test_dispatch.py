"""Cross-check interleaved questions against solvers that never select a route."""

# ruff: file-ignore[pytest-unittest-assertion]  # Follow this experiment's unittest suite.
from __future__ import annotations

from itertools import combinations, permutations, starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Euclidean
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.propagate import legal
from ai.inference.experiments.algorithms.selection.dispatch import Selector

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query

# Include labels outside machine integer range and a negative label.
A, B, C, D, E, F, G = 0, -1, 2**75, 2**75 + 1, -9, 4, 5


class DispatchTests(TestCase):
    """Every policy should return the complete set regardless of query order."""

    def check_batch(
        self,
        facts: list[Decision],
        queries: list[Query],
        expected: list[frozenset[int]],
    ) -> None:
        """Ask both orientations on the same instance, including repeated questions."""
        self.assertTrue(all(starmap(legal, queries)))
        self.assertTrue(all(legal(p, x, y) for p, x, y, _ in facts))
        for index, rules, adaptive in (
            ("auto", False, False),
            ("auto", False, True),
            ("auto", True, False),
            ("search", False, False),
            ("closure", False, False),
        ):
            model = Selector(
                facts,
                2 * len(queries),
                index=index,
                rules=rules,
                adaptive=adaptive,
                timeout_ms=2000,
            )
            batch = list(zip(queries, expected, strict=True))
            for (p, x, y), result in batch:
                self.assertEqual(
                    model.answer(p, x, y), result, (index, rules, adaptive, p, x, y)
                )
            for (p, x, y), result in reversed(batch):
                self.assertEqual(
                    model.answer(p, y, x),
                    {-v for v in result},
                    (index, rules, adaptive, p, y, x),
                )

    def check_linear(self, facts: list[Decision], queries: list[Query]) -> None:
        """Solve the same batch with independent linear expansion."""
        oracle = Linear(facts)
        self.check_batch(facts, queries, list(starmap(oracle.answer, queries)))

    def test_all_three_entity_questions_with_pairs(self) -> None:
        """Interleave all legal questions about three Entities and their three pairs."""
        pool: list[Point] = [A, B, C, (A, B), (A, C), (B, C)]
        questions: list[Query] = [
            (p, x, y) for p in pool for x, y in combinations(pool, 2) if legal(p, x, y)
        ]
        self.assertEqual(len(questions), 51)  # check_batch also reverses every pair.
        records: list[list[Decision]] = [
            [],
            [(A, B, C, -1)],
            [(A, C, B, 0)],
            [(A, B, (A, C), 0)],
            [(B, (A, C), (B, (A, C)), 0)],
            [(A, B, (A, C), 0), (B, A, C, -1)],
        ]
        for facts in records:
            oracle = Euclidean(facts)
            self.check_batch(facts, questions, list(starmap(oracle.answer, questions)))

    def test_disjoint_and_shared_orders(self) -> None:
        """Equivalent edge directions survive cancellation, duplication and rescaling."""
        disjoint: Decision = ((A, C), (B, C), (A, D), -1)
        facts: list[Decision] = [
            disjoint,
            ((C, A), (D, A), (C, B), 1),
            (C, D, A, 0),
            ((E, C), (E, A), (D, E), 0),
        ]
        queries: list[Query] = []
        for p, x, y, z in permutations((A, B, C, D)):
            queries.extend(
                [
                    (p, x, y),
                    ((p, z), x, y),
                    ((p, y), (x, y), (p, z)),
                    ((p, F), (x, F), (y, F)),
                ]
            )
        self.check_linear(facts, queries)

    def test_signed_graph_with_other_alternatives(self) -> None:
        """Only some of the questions fit the fixed-alternative record."""
        facts: list[Decision] = [
            ((A, B), D, E, 0),
            ((B, C), E, D, 0),
            ((C, A), D, E, 0),
            (F, E, D, 1),
        ]
        self.check_linear(
            facts,
            [
                (A, D, E),
                (A, B, C),
                ((A, F), D, E),
                ((B, (C, F)), E, D),
                ((F, G), (E, G), (D, G)),
                ((A, F), (D, B), (C, E)),
                (G, D, E),
                (A, D, E),
            ],
        )

    def test_disconnected_triangles(self) -> None:
        """Adding two disjoint records leaves each triangle's answers unchanged."""
        left: list[Decision] = [(A, B, (A, C), 0)]
        right: list[Decision] = [(E, (E, G), F, 0)]
        first, second = Euclidean(left), Euclidean(right)
        queries: list[Query] = [(B, A, C), (F, E, G), (A, B, C), (G, F, E)]
        expected = [
            solver.answer(*q)
            for q, solver in zip(queries, [first, second, first, second], strict=True)
        ]
        self.assertEqual(expected[0], {-1, 0})
        self.check_batch(left + right, queries, expected)

    def test_forced_coincidence_is_not_a_new_entity(self) -> None:
        """The original label still excludes a second Entity at the same point."""
        midpoint = (A, C)
        facts: list[Decision] = [(B, midpoint, (B, midpoint), 0)]
        oracle = Euclidean(facts)
        questions: list[Query] = [
            (B, A, C),
            (D, B, midpoint),
            (D, midpoint, (D, midpoint)),
            (D, (B, A), (midpoint, A)),
            (B, A, C),
        ]
        expected = list(starmap(oracle.answer, questions))
        self.assertEqual(expected[2], {1})
        self.check_batch(facts, questions, expected)

    def test_repeated_collection_alternatives(self) -> None:
        """Changing pairing and orientation preserves the same four equal shares."""
        first = ((A, B), (C, D))
        regrouped = ((B, D), (A, C))
        other = ((A, C), (D, F))
        facts: list[Decision] = [
            (E, first, other, -1),
            (G, other, first, 0),
            (11, first, other, 1),
            (12, other, first, 1),
            ((E, F), A, B, 0),
            (F, A, B, -1),
            (G, B, A, -1),
        ]
        self.check_linear(
            facts,
            [
                ((G, E), regrouped, other),
                ((E, G), other, first),
                ((E, G), B, A),
                ((11, E), regrouped, other),
                ((G, 12), first, other),
                ((G, 12), A, C),
                ((F, E), A, B),
            ],
        )

    def test_first_query_cannot_change_later_answers(self) -> None:
        """A dense record can favor different indexes depending on the first question."""
        facts: list[Decision] = [
            (A, B, C, -1),
            (C, A, B, -1),
            (B, C, D, -1),
            (D, B, A, -1),
            (D, A, C, -1),
            (A, B, D, -1),
        ]
        questions: list[Query] = [
            (((A, E), (F, G)), ((B, F), (E, G)), ((E, F), (C, G))),
            (A, C, D),
            (A, E, B),
        ]
        oracle = Linear(facts)
        for order in permutations(questions):
            model = Selector(facts, len(order), adaptive=True)
            for question in order:
                self.assertEqual(model.answer(*question), oracle.answer(*question))
