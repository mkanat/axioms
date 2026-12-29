"""Check exact balanced inference and the domain restrictions of the solver."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.linear import Linear

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.linear import Participant


class LinearTests(TestCase):
    """Compare the linear solver with deductions from the paper."""

    def test_reverse_agreement(self) -> None:
        """A Collection tie and one member's preference force the other member."""
        solver = Linear([((0, 1), 2, 3, 0), (0, 2, 3, 1)])
        self.assertEqual(solver.answer(1, 2, 3), {-1})
        self.assertEqual(solver.answer(1, 3, 2), {1})
        self.assertEqual(solver.answer((1, 0), 3, 2), {0})
        self.assertEqual(solver.answer(4, 2, 3), {-1, 0, 1})

    def test_unequal_terms(self) -> None:
        """In the matching paper's example the last premise changes all to one."""
        facts = [(0, 1, 3, -1), (0, 2, 4, -1), (3, 4, 1, -1)]
        question = (0, (1, 2), (3, 4))
        self.assertEqual(Linear(facts).answer(*question), {-1, 0, 1})
        facts.append((1, 3, 2, -1))
        self.assertEqual(Linear(facts).answer(*question), {-1})

    def test_repeated_queries(self) -> None:
        """Keep strict trials out of subsequent checks, including ties."""
        solver = Linear([(0, 1, 2, 0), (2, 0, 1, -1), (1, 2, 3, 0)])
        for _ in range(2):
            self.assertEqual(solver.answer(1, 0, 3), {-1})
            self.assertEqual(solver.answer(1, 2, 3), {0})
            self.assertEqual(solver.answer(1, 3, 0), {1})

    def test_deep(self) -> None:
        """The only preference has a weight smaller than machine precision."""

        def nest(member: Participant) -> Participant:
            return (1, member)

        subject: Participant = 0
        for _ in range(1200):
            subject = nest(subject)
        solver = Linear([(0, 2, 3, -1), (1, 2, 3, 0)])
        self.assertEqual(solver.answer(subject, 2, 3), {-1})

    def test_unbalanced(self) -> None:
        """Reject a nonzero coefficient sum in either the record or the query."""
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            Linear([(0, 1, (0, 2), 0)])
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            Linear([(1, 0, 2, 0)]).answer(0, 1, (0, 2))
