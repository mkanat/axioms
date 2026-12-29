"""Verify the independent question generators and four-Entity sign test."""

# ruff: file-ignore[pytest-unittest-assertion,private-member-access]  # Exercise internal oracles.
from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Euclidean
from ai.inference.experiments.algorithms.propagation import crosscheck
from ai.inference.experiments.algorithms.propagation.propagate import legal

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class CrossCheckTests(TestCase):
    """Keep all checked inputs legal and count each original question once."""

    def test_questions(self) -> None:
        """A simple three-Entity record has 51 queries up to orientation."""
        _, questions = next(crosscheck.simple())
        self.assertEqual(len(questions), 51)
        for records in (crosscheck.nested(), crosscheck.midpoint()):
            for facts, queries in records:
                self.assertTrue(all(starmap(legal, queries)))
                self.assertTrue(all(legal(p, x, y) for p, x, y, _ in facts))

    def test_fixed(self) -> None:
        """Check both allowed and excluded point tangencies against coordinates."""
        a, b, c, d = range(4)
        m = (a, c)
        facts: list[Decision] = [(b, m, (b, m), 0)]
        oracle = Euclidean(facts)
        for q in (
            (d, m, (d, m)),
            (d, (a, b), (d, (a, b))),
            (d, b, c),
            ((a, b), (b, c), (a, d)),
            (c, (d, b), ((d, a), (d, c))),
        ):
            self.assertEqual(crosscheck._midpoint_answer(facts, q), oracle.answer(*q))
