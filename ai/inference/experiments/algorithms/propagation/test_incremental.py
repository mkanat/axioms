"""Test append-only inference, including invalidation and drawing checks."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.propagation.incremental import Stream, suites

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision


class IncrementalTests(TestCase):
    """Compare prefix results with analytic bounds and the original exact solver."""

    def test_partial(self) -> None:
        """An equality can shrink a previously open question to just two answers."""
        for suite in ("partial", "forced", "equality"):
            generate, methods = suites()[suite]
            case = generate(42)
            for name, setup in methods.items():
                with self.subTest(suite=suite, name=name):
                    model = setup(case)
                    self.assertEqual(
                        list(starmap(model.answer, case.questions)), case.reference
                    )

    def test_interleaving(self) -> None:
        """Account for all new rows since a question last appeared."""
        a, b, c, d = range(4)
        updates: list[Decision] = [
            (d, a, b, 0),
            (a, b, (a, c), 0),
            (c, (a, c), b, -1),
            (a, b, d, -1),
            (a, d, c, -1),
        ]
        for mode in ("Reuse", "Witness"):
            stream = Stream(updates, mode)
            self.assertEqual(stream.answer(b, a, c), {-1, 0, 1})
            self.assertEqual(stream.answer(b, a, c), {-1, 0})
            self.assertEqual(stream.answer(d, a, b), {0})
            self.assertEqual(stream.answer(b, a, c), {-1})
            self.assertEqual(stream.answer(b, a, c), {-1})

    def test_witness(self) -> None:
        """A rational drawing of a tie can accommodate later strict decisions."""
        a, b, c, d = range(4)
        updates: list[Decision] = [
            (d, a, b, 0),
            (a, b, (a, c), 0),
            (a, b, c, -1),
            (a, b, (b, c), -1),
        ]
        stream = Stream(updates, "Witness")
        responses = [stream.answer(b, a, c) for _ in updates]
        self.assertEqual(responses[-1], {-1, 0})
        self.assertGreater(stream.hits, 0)

    def test_random(self) -> None:
        """Check freshly compiled prefixes on nested comparisons with known witnesses."""
        for suite in ("repeated", "fresh", "triangle"):
            generate, methods = suites()[suite]
            case = generate(12)
            expected = [
                Hybrid(case.facts[:i]).answer(*q)
                for i, q in enumerate(case.questions, 1)
            ]
            for name, setup in methods.items():
                with self.subTest(suite=suite, name=name):
                    self.assertEqual(
                        list(starmap(setup(case).answer, case.questions)), expected
                    )
