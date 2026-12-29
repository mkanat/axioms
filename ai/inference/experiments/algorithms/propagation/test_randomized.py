"""Check random sampling and the drawing-based comparisons."""

# ruff: file-ignore[pytest-unittest-assertion, private-member-access]
from __future__ import annotations

from unittest import TestCase

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.propagation.propagate import legal
from ai.inference.experiments.algorithms.propagation.randomized import suites
from ai.inference.experiments.algorithms.replay import by_gram


class RandomTests(TestCase):
    """Check held-out status, complete answer sets and exact witnesses."""

    def test_sampling(self) -> None:
        """Constraints connect every Entity and exclude both target orientations."""
        sizes = {"triple": 3, "square": 4, "line": 4, "five": 5, "sparse": 16}
        for name, (sample, _) in suites().items():
            for seed in range(10):
                case = sample(seed)
                (q,) = case.questions
                target = geometry._row(*q)
                rows = [(geometry._row(p, x, y), v) for p, x, y, v in case.facts]
                self.assertTrue(legal(*q))
                self.assertTrue(all(legal(p, x, y) for p, x, y, _ in case.facts))
                ids, kept = geometry._connected(rows[0][0], rows)
                self.assertEqual(len(kept), len(rows))
                self.assertEqual(len(ids), sizes[name])
                for row, _ in rows:
                    self.assertNotEqual(row, target)
                    self.assertNotEqual(row, {k: -v for k, v in target.items()})
                self.assertEqual(
                    name == "sparse", all(sum(row.values()) == 0 for row, _ in rows)
                )

    def test_oracle(self) -> None:
        """Check complete outputs by an independent geometric formulation."""
        for name in ("triple", "line", "square"):
            sample, methods = suites()[name]
            for seed in range(4):
                case = sample(seed)
                (q,) = case.questions
                answers = (
                    geometry.Euclidean(case.facts).answer(*q)
                    if name == "triple"
                    else by_gram(case)
                )
                self.assertLessEqual(case.reference[0], answers)
                for factory in methods.values():
                    self.assertEqual(factory(case).answer(*q), answers)
