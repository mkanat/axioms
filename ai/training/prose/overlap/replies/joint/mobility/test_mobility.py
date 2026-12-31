"""Reconstruct alternative positions directly from tiny training paragraphs."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import subprocess
import unittest
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.collections.audit import OFFSETS
from ai.training.prose.overlap.replies.joint.mobility.report import (
    CROSSINGS,
    MOVE,
    PAIRS,
    REQUEST,
    Comparison,
    Experiment,
    alternative,
    joint,
    panels,
    signed,
    trials,
)
from ai.training.prose.overlap.replies.joint.run import prepare
from ai.training.prose.overlap.replies.joint.test_joint import ALPHA, fixture, training
from ai.training.prose.overlap.run import compile_scan


def shift(a: int, b: int, moving: int) -> set[tuple[int, int]]:
    """Hold two coordinates still while varying the third on the number line."""
    seen = set()
    for target in range(-6, 12):
        numbers = [a, b, 5]
        i = 2 - moving
        if numbers[i] == target:
            continue
        numbers[i] = target
        x, y, c = numbers
        if x < y < c and c - x <= 5:
            seen.add((y - x, c - x))
    return seen


class Mobility(unittest.TestCase):
    """Test geometry, orientation and projections including skipped positions."""

    def test_relocation(self) -> None:
        """Each change of origin has exactly twenty extra opportunities."""
        for which in range(3):
            total = 0
            for i, (a, b) in enumerate(PAIRS):
                candidates = shift(a, b, which)
                self.assertEqual(
                    sum(1 << OFFSETS.index(q) for q in candidates), MOVE[i][which]
                )
                total += len(candidates)
            self.assertEqual(total, 20)
        for i, choices in enumerate(MOVE):
            self.assertEqual(sum(choices), choices[0] | choices[1] | choices[2])
            self.assertFalse(sum(choices) & REQUEST[i])

    def test_sets(self) -> None:
        """Retain the distinction between incomparable sets and equal sizes."""
        for a, b in product(range(16), repeat=2):
            x = {i for i in range(4) if a & (1 << i)}
            y = {i for i in range(4) if b & (1 << i)}
            result = Comparison(4, a, b, int(not x), int(not y))
            expected = 0 if x < y else 1 if y == x else 2 if x > y else 3
            self.assertEqual(result.relation(), expected)
            self.assertEqual(result.size(), 1 + (len(x) < len(y)) - (len(x) > len(y)))
        known = tuple(REQUEST)
        full = (1023,) * 10
        for j in range(3):
            result = alternative(tuple(range(10)), known, full, j)
            self.assertEqual(result.opportunities, 20)
            self.assertEqual(result.rival.bit_count(), 20)
            self.assertEqual((result.fixed_a, result.fixed_b), (10, 1))
            self.assertEqual(
                (result.size(), result.fixed(), result.relation()), (2, 0, 0)
            )

    def test_ledger(self) -> None:
        """Compare a compact projection to exhaustive coordinate choices."""
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            sources = fixture(directory)
            prepare(sources, ALPHA, directory)
            (directory / "collections").mkdir()
            subprocess.run(
                [
                    compile_scan("collections/observe", directory),
                    directory / "text",
                    directory,
                ],
                check=True,
            )
            study = Experiment(sources, directory)
            [trial] = list(trials(directory))
            for i, words in enumerate((trial.issued, trial.rival)):
                pair = signed(study.original[0][i], 0)
                found = joint(study.joint, words, trial.a if i == 0 else trial.b, pair)
                for k, (x, y) in enumerate(PAIRS):
                    expected = {
                        (b - a, c - a)
                        for row in training()
                        for a, b, c in combinations(range(len(row)), 3)
                        if c - a <= 5
                        and (row[a], row[b], row[c]) == (words[x], words[y], words[5])
                    }
                    self.assertEqual(
                        found[k], sum(1 << OFFSETS.index(j) for j in expected)
                    )
            study.add(trial)
            self.assertEqual(study.rows[("example", "shared", "issued")].shared, 1)
            self.assertNotIn(("example", "same", "issued"), study.rows)
            same = trial._replace(a=trial.b)
            self.assertIn("strict", list(panels(same, 1, equal=True)))
            self.assertNotIn("strict", list(panels(same, 1, equal=False)))
            with self.assertRaises(ValueError):
                study.add(trial._replace(a=trial.a ^ CROSSINGS[0]))
