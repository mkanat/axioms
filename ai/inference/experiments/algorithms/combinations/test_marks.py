"""Exercise coincidence certificates and the full fallback."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from unittest import TestCase
from unittest.mock import patch

from ai.inference.experiments.algorithms.combinations.marks import Cached, Marks, suites


class MarksTests(TestCase):
    """Keep exact answers for partial, forced and undetermined questions."""

    def test_same_mark(self) -> None:
        """Both orders of a nested coincident pair must skip geometry."""
        x = (0, 2)
        m = (0, x)
        model = Marks([(1, 0, x, 0), (0, m, 1, 0), (0, 1, m, 0)])
        with patch.object(Cached, "answer", side_effect=AssertionError):
            self.assertEqual(model.answer(3, 1, m), {0})
            self.assertEqual(model.answer((0, 3), m, 1), {0})

    def test_incomplete_proof(self) -> None:
        """A single equality restricts B without proving coincidence."""
        model = Marks([(0, 1, (0, 2), 0)])
        self.assertEqual(model.answer(1, 0, 2), {-1, 0})
        self.assertEqual(model.answer(3, 1, (0, 2)), {-1, 0, 1})

    def test_answers(self) -> None:
        """Check all three regimes against constructive expectations."""
        for create, methods in suites().values():
            case = create(91)
            for setup in methods.values():
                model = setup(case)
                for query, expected in zip(case.questions, case.reference, strict=True):
                    self.assertEqual(model.answer(*query), expected)
