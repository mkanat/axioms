"""Check shortest explanations against subsets of the original decisions."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]
from __future__ import annotations

from itertools import combinations, product
from random import Random
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.propagation.shortest import Meet, Shortest

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row

type Query = tuple[int, int, int]


def _methods(rows: list[Row]) -> list[Shortest]:
    return [Shortest(rows), Shortest(rows, guided=True), Meet(rows)]


class ShortestTests(TestCase):
    """The explanation is a contiguous directed path and minimum in cardinality."""

    def _check_chain(
        self,
        rows: list[Row],
        question: Query,
        allowed: frozenset[int],
        proof: list[int],
    ) -> None:
        if len(allowed) > 1:
            self.assertEqual(proof, [])
            return
        p, a, b = question
        start, goal = ({p, b}, {p, a}) if 1 in allowed else ({p, a}, {p, b})
        strict = False
        for i in proof:
            self.assertTrue(0 <= i < len(rows))
            u, x, y, sign = rows[i]
            if sign > 0 or (sign == 0 and start == {u, y}):
                x, y = y, x
            self.assertEqual(start, {u, x})
            start = {u, y}
            strict |= bool(sign)
        self.assertEqual(start, goal)
        self.assertEqual(strict, 0 not in allowed)

    def _oracle(self) -> tuple[list[Query], dict[Row, int], int]:
        pairs = list(combinations(range(4), 2))
        questions = [(p, a, b) for p in range(4) for a, b in pairs if p not in {a, b}]
        orders = [
            ranks
            for ranks in product(range(6), repeat=6)
            if len(set(ranks)) == max(ranks) + 1
        ]
        self.assertEqual(len(orders), 4683)
        masks: dict[Row, int] = {}
        for p, a, b in questions:
            i = pairs.index((min(p, a), max(p, a)))
            j = pairs.index((min(p, b), max(p, b)))
            for k, ranks in enumerate(orders):
                sign = (ranks[i] > ranks[j]) - (ranks[i] < ranks[j])
                row = (p, a, b, sign)
                masks[row] = masks.get(row, 0) | (1 << k)
        return questions, masks, len(orders)

    def test_all_subsets(self) -> None:
        """Find all shortest supports by intersecting masks of 4,683 weak orders."""
        rng = Random(3458)
        questions, masks, count = self._oracle()
        all_orders = (1 << count) - 1
        for _ in range(48):
            witness = 1 << rng.randrange(count)
            rows = rng.sample(
                [row for row, allowed in masks.items() if allowed & witness], 7
            )
            sets = [all_orders]
            for row in rows:
                sets += [s & masks[row] for s in sets]
            self.assertTrue(sets[-1])
            methods = _methods(rows)
            for q in questions:
                outcomes = frozenset(v for v in (-1, 0, 1) if sets[-1] & masks[(*q, v)])
                minimum = 0
                if len(outcomes) == 1:
                    mask = masks[(*q, next(iter(outcomes)))]
                    minimum = min(
                        i.bit_count() for i, s in enumerate(sets) if s & mask == s
                    )
                for method in methods:
                    answer, proof = method.explain(*q)
                    self.assertEqual(answer, outcomes)
                    self.assertEqual(len(proof), minimum)
                    self._check_chain(rows, q, answer, proof)

    def test_ties_and_crossings(self) -> None:
        """Cross subjects, count each tie separately, and reverse a strict query."""
        ties = [(1, 0, 3, 0), (3, 1, 2, 0), (2, 3, 0, 0)]
        strict = [*ties[:-1], (2, 3, 0, -1)]
        for method in _methods(ties):
            self.assertEqual(method.explain(0, 1, 2), ({0}, [0, 1, 2]))
            self.assertEqual(method.explain(0, 2, 1), ({0}, [2, 1, 0]))
        for method in _methods(strict):
            self.assertEqual(method.explain(0, 2, 1), ({1}, [0, 1, 2]))
            self.assertEqual(method.explain(0, 2, 8), ({-1, 0, 1}, []))
        for method in _methods([*strict, (0, 1, 2, -1)]):
            self.assertEqual(method.explain(0, 2, 1), ({1}, [3]))
