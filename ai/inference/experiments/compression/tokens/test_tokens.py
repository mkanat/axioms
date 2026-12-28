"""Check the links from proposed weight deletions to observable token choices."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import torch
from ai.inference.experiments.behavior.failed.judgments.ask import measure
from ai.inference.experiments.compression.tokens.alignment import (
    cosine_ranks,
    evaluate,
    forecasts,
)
from ai.inference.experiments.compression.tokens.basis import (
    Fact,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.learn import check_runtime, learn, rows
from ai.inference.experiments.compression.tokens.premises import (
    read_premises,
    write_premises,
)
from ai.inference.experiments.compression.tokens.reduce import (
    distances,
    mismatches,
    remove_columns,
    satisfies,
)
from ai.inference.experiments.compression.tokens.scale import safe_pairs
from ai.inference.experiments.compression.tokens.transfer import compare


class Geometry(TestCase):
    """Verify direct and inferred decisions, including counterexamples."""

    def test_exact(self) -> None:
        """Distinguish two exact squared distances that round to the same double."""
        table = [[0.0, 0.0], [1.0, 0.0], [1.0, 2.0**-30]]
        values = distances(table)
        self.assertEqual(values[1] - values[0], 1)
        self.assertLess(values[0], values[1])
        with self.assertRaisesRegex(AssertionError, "Runtime changed"):
            check_runtime(torch.tensor(table, dtype=torch.double), values)
        self.assertEqual(cosine_ranks([[1.0, 0.0], [2.0, 0.0], [-1.0, 0.0]]), [0, 1, 1])

    def test_joint(self) -> None:
        """Show that two safe edits can fail together and the converse."""
        both = [[0, 0, 0], [0, 0, 1], [1, 1, 2]]
        neither = [[0, 0, 0], [0, 3, 2], [2, 1, 3]]
        a, b = remove_columns(both), remove_columns(neither)
        self.assertTrue({0, 1}.issubset(a.single))
        self.assertNotIn((0, 1), safe_pairs(both, a.basis))
        self.assertTrue({0, 1}.isdisjoint(b.single))
        self.assertIn((0, 1), safe_pairs(neither, b.basis))

    def test_deletions(self) -> None:
        """Compare the certificate to an independent oracle on every subset."""
        for table in [
            [[0, 0, 0, 0], [0, 1, 1, 0], [1, 0, 0, 1], [1, 1, 1, 1]],
            [[2, -1, 4, 1], [0, -3, 1, 0], [1, 0, 0, 1], [1, 1, 1, 1]],
            [[0, 0, 0, 0], [0, 0, 0, 1], [2, 3, 1, 1], [1, 1, 0, 1]],
        ]:

            def direct(
                kept: tuple[int, ...], values: list[list[int]] = table
            ) -> list[int]:
                return [
                    sum((x[i] - y[i]) ** 2 for i in kept)
                    for x, y in combinations(values, 2)
                ]

            cols = tuple(range(4))
            result = remove_columns(table)
            before = direct(cols)
            self.assertEqual(mismatches(4, before, direct(result.kept)), 0)
            pairs = safe_pairs(table, result.basis)
            for count in range(1, 5):
                for keep in combinations(cols, count):
                    after = direct(keep)
                    equal = all(
                        ((before[i] < before[j]) == (after[i] < after[j]))
                        and ((before[i] > before[j]) == (after[i] > after[j]))
                        for i, j in [
                            (0, 1),
                            (0, 2),
                            (1, 2),
                            (0, 3),
                            (0, 4),
                            (3, 4),
                            (1, 3),
                            (1, 5),
                            (3, 5),
                            (2, 4),
                            (2, 5),
                            (4, 5),
                        ]
                    )
                    drop = tuple(c for c in cols if c not in keep)
                    self.assertEqual(satisfies(result.basis, after), equal)
                    if len(drop) == 1:
                        self.assertEqual(drop[0] in result.single, equal)
                    elif len(drop) == 2:
                        self.assertEqual(drop in pairs, equal)

    def test_fit(self) -> None:
        """Rebuild embeddings from published premises without the checkpoints."""
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        for model, size, width in [
            ("pythia", 167, 8),
            ("gpt2", 160, 7),
            ("smol", 161, 7),
            ("instruct", 160, 7),
        ]:
            path = Path(__file__).with_name("evidence") / f"{model}.csv"
            evidence = read_premises(path)
            self.assertEqual(len(evidence.facts), size)
            with TemporaryDirectory() as tmp:
                saved = Path(tmp) / path.name
                write_premises(saved, evidence)
                self.assertEqual(saved.read_bytes(), path.read_bytes())
            learned = learn(evidence, width)
            self.assertEqual(learned.dtype, torch.float16)
            self.assertEqual(
                mismatches(15, evidence.ranks(), distances(rows(learned))), 0
            )
            check_runtime(learned, evidence.ranks())

    def test_missing(self) -> None:
        """Refuse to predict an unresolved comparison from an arbitrary extension."""
        with self.assertRaisesRegex(ValueError, "open"):
            learn(reduce_facts(3, [Fact(0, 1)]), 2)
        facts = reduce_facts(3, neighbors(3, [1, 2, 1]))
        self.assertFalse(satisfies(facts, [1, 2, 0]))


class Observation(TestCase):
    """Check what a change to the model's choice actually means."""

    def test_tie(self) -> None:
        """Separate exact logit ties from strict selection of the word equal."""
        words = ("dog", "car", "equal")
        before = measure(words, [1, 2, 3], torch.tensor([10.0, 3.0, 3.0, 1.0]))
        after = measure(words, [1, 2, 3], torch.tensor([10.0, 3.0, 2.0, 4.0]))
        self.assertEqual((before.choice, before.margin), ("abstain", 0))
        self.assertEqual((after.choice, after.margin), ("equal", 1))
        self.assertEqual(before.winner, after.winner)
        q = ("cat", "dog", "car")
        counts = compare({q: before}, {q: after})
        self.assertEqual(counts["abstention"], 1)
        self.assertEqual(counts["strict"], 0)
        self.assertEqual(counts["full_strict"], 0)
        self.assertEqual(counts["changed_scores"], 1)

    def test_withhold(self) -> None:
        """Changing only the target leaves its prediction intact and can lose a hit."""
        words = ("cat", "dog", "car")
        table = [[1.0, 1.0], [1.0, 2.0], [1.0, 4.0]]
        original = {
            words: ("dog", "dog"),
            ("dog", "cat", "car"): ("cat", "cat"),
            ("car", "cat", "dog"): ("dog", "dog"),
        }
        changed = {**original, words: ("dog", "car")}
        old = forecasts(words, table, original)
        new = forecasts(words, table, changed, require_repeat=original)
        self.assertEqual(old[words], new[words])
        self.assertEqual(old[words]["rule"], "dog")
        hits = evaluate({words: old[words]}, original, changed)
        self.assertEqual(hits["rule_first"], 1)
        self.assertEqual(hits["rule_second"], 0)
        self.assertEqual(hits["rule_both"], 0)
