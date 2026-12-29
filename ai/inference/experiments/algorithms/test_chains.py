"""Check both chain algorithms against exhaustive orders and long known chains."""

# ruff: file-ignore[pytest-unittest-assertion, suspicious-non-cryptographic-random-usage]

from __future__ import annotations

from itertools import combinations, pairwise, permutations, product
from random import Random
from unittest import TestCase

from ai.inference.experiments.algorithms.chains import Closure, Search


class ChainTests(TestCase):
    """Exercise ties, strict paths, missing pairs and crossings between subjects."""

    def test_class_ids(self) -> None:
        """Include isolated ties and order every strict edge from high to low."""
        graph = Closure([(0, 1, 2, 0), (1, 0, 3, -1), (4, 5, 6, 0)])
        shorter = graph.class_id((0, 2))
        longer = graph.class_id((3, 1))
        if shorter is None or longer is None:
            self.fail("Missing class for a recorded pair")
        self.assertGreater(shorter, longer)
        self.assertEqual(shorter, graph.class_id((1, 0)))
        self.assertIsNotNone(graph.class_id((4, 5)))
        self.assertEqual(graph.class_id((4, 5)), graph.class_id((6, 4)))
        self.assertIsNone(graph.class_id((4, 7)))

    def test_all_weak_orders(self) -> None:
        """Filter all weak orderings of six distances by random partial records."""
        rng = Random(7182)
        pair_index = {edge: i for i, edge in enumerate(combinations(range(4), 2))}
        questions = list(permutations(range(4), 3))

        def index(a: int, b: int) -> int:
            return pair_index[(min(a, b), max(a, b))]

        comparisons = [(index(a, b), index(a, c)) for a, b, c in questions]
        orders = [
            ranks
            for ranks in product(range(6), repeat=6)
            if len(set(ranks)) == max(ranks) + 1
        ]
        self.assertEqual(len(orders), 4683)
        for size in range(0, len(questions) + 1, 2):
            for _ in range(3):
                chosen = rng.choice(orders)
                facts = []
                feasible = orders
                for k in rng.sample(range(len(questions)), size):
                    i, j = comparisons[k]
                    answer = (chosen[i] > chosen[j]) - (chosen[i] < chosen[j])
                    facts.append((*questions[k], answer))
                    feasible = [
                        r for r in feasible if (r[i] > r[j]) - (r[i] < r[j]) == answer
                    ]
                search = Search(facts)
                closure = Closure(facts)
                for question, (i, j) in zip(questions, comparisons, strict=True):
                    allowed = {(r[i] > r[j]) - (r[i] < r[j]) for r in feasible}
                    self.assertEqual(search.answer(*question), allowed)
                    self.assertEqual(closure.answer(*question), allowed)
                for (left, i), (right, j) in product(pair_index.items(), repeat=2):
                    forced = all(r[i] <= r[j] for r in feasible)
                    self.assertEqual(search.reachable(left, right), forced)
                    self.assertEqual(closure.reachable(left, right), forced)

    def test_long_chain(self) -> None:
        """Visit all pairs once using modular steps on a prime number of Entities."""
        n = 67
        vertices = [0]
        for step in range(1, (n + 1) // 2):
            vertices.extend((step * i) % n for i in range(1, n + 1))
        pairs = list(pairwise(vertices))
        self.assertEqual(len({frozenset(edge) for edge in pairs}), n * (n - 1) // 2)
        rng = Random(120)
        facts = []
        ranks = [0]
        for (a, b), (_, c) in pairwise(pairs):
            answer = rng.choice((-1, -1, 0))
            facts.append((b, a, c, answer))
            ranks.append(ranks[-1] - answer)
        rng.shuffle(facts)
        search = Search(facts)
        closure = Closure(facts)
        for i, j in pairwise(rng.sample(range(len(pairs)), 200)):
            expected = ranks[i] <= ranks[j]
            self.assertEqual(search.reachable(pairs[i], pairs[j]), expected)
            self.assertEqual(closure.reachable(pairs[i], pairs[j]), expected)
            self.assertEqual(
                closure.class_id(pairs[i]) == closure.class_id(pairs[j]),
                ranks[i] == ranks[j],
            )
        for engine in (search, closure):
            self.assertEqual(engine.answer(0, 1, vertices[-2]), {-1})
            self.assertEqual(engine.answer(0, n, n + 1), {-1, 0, 1})
            self.assertTrue(engine.reachable((n, 1), (1, n)))
            self.assertFalse(engine.reachable((n, 1), (n, 2)))
