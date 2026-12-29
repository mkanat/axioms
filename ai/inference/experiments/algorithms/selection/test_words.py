"""Check the interleaved word workload without requiring the external corpus."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from collections import Counter
from itertools import starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.selection.words import suites

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row


class WordTests(TestCase):
    """A star of ties per subject leaves many two-step ties to discover."""

    def test_mix(self) -> None:
        """Check composition and fresh construction with compatible answers."""
        labels = range(24)
        facts: list[Row] = []
        for p in labels:
            first, *rest = [a for a in labels if a != p]
            facts.extend((p, first, second, 0) for second in rest)
        make, methods = suites(facts)["words_mix"]
        case = make(501)
        self.assertEqual(case, make(501))
        self.assertNotEqual(case.questions, make(502).questions)
        self.assertEqual(case.facts, facts)
        self.assertEqual(
            Counter(
                (isinstance(p, tuple), isinstance(a, tuple), isinstance(b, tuple))
                for p, a, b in case.questions
            ),
            {
                (False, False, False): 500,
                (True, False, False): 400,
                (True, True, True): 50,
                (False, True, True): 50,
            },
        )
        for setup in methods.values():
            self.assertEqual(
                list(starmap(setup(case).answer, case.questions)),
                [frozenset({0})] * 1000,
            )
