# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check whole token containment, multiplicities and cross-split exposure."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.descriptions.quality import Counts, Pair, lengths, relation


class TestCounts(unittest.TestCase):
    """Test the diagnostic counts without requiring the release."""

    def test_relation(self) -> None:
        """Substrings inside another Mass fail the whole token test."""
        for description, label in (
            ("a b a c .", "equal"),
            ("a c", "run"),
            ("a a", "ordered"),
            ("c b a", "permuted"),
            ("b b", "reused"),
            ("d", "new"),
        ):
            self.assertEqual(relation(Pair("a b a c .", description)), label)
        self.assertEqual(relation(Pair("the cart", "car")), "new")

    def test_quantile(self) -> None:
        """Use the lowest length with the required cumulative count."""
        self.assertEqual(lengths(Counter()), {})
        result = lengths(Counter({1: 4, 3: 6, 2: 10}))
        self.assertEqual(result, {"p05": 1, "p50": 2, "p95": 3, "p99": 3, "max": 3})

    def test_overlap(self) -> None:
        """An earlier repeat contributes once per evaluated ordinal."""
        with TemporaryDirectory() as name:
            folder = Path(name)
            for split, first, short in (
                ("train", "one\ntwo\none\nfour\n", "X\ny\nx\n\n"),
                ("dev", "ONE\none\nOne\nFOUR\n\ntwo\n", "x\nX\ny\nz\nz\n\n"),
            ):
                (folder / f"{split}.first.txt").write_text(first, encoding="utf-8")
                (folder / f"{split}.clean.txt").write_text(short, encoding="utf-8")
            dev = Counts(folder, "dev")
            dev.measure()
            result = dev.report()
            self.assertEqual(result["counts"]["pairs"], 4)
            self.assertEqual(result["counts"]["short_singletons"], 2)
            self.assertEqual(
                result["train"],
                {
                    "pair": 2,
                    "first": 3,
                    "short": 3,
                    "both_separately": 1,
                    "neither": 1,
                    "new_distinct_short": 1,
                },
            )
            with self.assertRaises(ValueError):
                dev.compare("test")
