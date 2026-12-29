"""Check generated witnesses and full answer sets outside the measured trials."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import starmap
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.selection.batches import generate, suites


class BatchTests(TestCase):
    """Test generation on smaller records with an independent linear solver."""

    def test_heterogeneous(self) -> None:
        """A randomly interleaved batch includes each query shape twice."""
        for stride in (1, 4, 20):
            case = generate(82760, n=18, count=8, kind="mixed", stride=stride)
            self.assertEqual(len(case.questions), 8)
            self.assertEqual(len(case.facts), len(range(0, 18 * 16, stride)))
            expected = list(starmap(Linear(case.facts).answer, case.questions))
            for witness, possible in zip(case.reference, expected, strict=True):
                self.assertLessEqual(witness, possible)
            for method, setup in suites()["sparse_mix"][1].items():
                self.assertEqual(
                    list(starmap(setup(case).answer, case.questions)), expected, method
                )

    def test_adjacent(self) -> None:
        """When no adjacent decision is omitted every individual answer is forced."""
        case = generate(12300, n=18, count=24, kind="entity")
        self.assertTrue(case.complete)
        for method, setup in suites()["dense_96"][1].items():
            self.assertEqual(
                list(starmap(setup(case).answer, case.questions)),
                case.reference,
                method,
            )
