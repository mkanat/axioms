"""Small alignments whose evidence and expected tie credits are known."""

# ruff: file-ignore[pytest-unittest-assertion]  # These checks run with unittest.
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.recursion.run import (
    Results,
    align,
    direct,
    observe,
    quota_credit,
    rank,
    regroup,
    selection_scores,
    unique,
    witness_pairs,
)
from ai.training.recursion.stability import possible, project, select
from ai.training.recursion.transfer import paragraphs


class TestRecursion(unittest.TestCase):
    """Check that new rows require the advertised number of re-alignments."""

    def test_cycle(self) -> None:
        """Recounting can separate the two Masses that just came together."""
        training = ["x a .", "x b ."] * 3 + ["a a .", "b a ."] * 2
        with TemporaryDirectory() as directory:
            path = Path(directory) / "training"
            path.write_text("\n".join(training), encoding="utf-8")
            data = observe(path)
        first = regroup(data, {})
        self.assertEqual(first, {"a": "a", "b": "a"})
        self.assertEqual(regroup(data, first), {})
        self.assertEqual(project(select(data, peaks=True), first), first)
        self.assertEqual(possible(data.rows, first), 4)

    def test_column_shares(self) -> None:
        """Include punctuation and competitors outside the intersection in totals."""
        training = ["l x"] * 6 + ["l y"] * 3 + ["l .", "x r"] + ["y r"] * 3
        with TemporaryDirectory() as directory:
            path = Path(directory) / "training"
            path.write_text("\n".join(training), encoding="utf-8")
            data = observe(path)
        pair = ("l", "r")
        counts = direct(data, pair)
        self.assertEqual(counts, {"x": 7, "y": 6})
        self.assertEqual(witness_pairs(data, pair, counts), {"x": 6, "y": 9})
        support = selection_scores(data, pair, "x", counts)
        self.assertEqual(support["gap"], 1)
        self.assertEqual(support["smaller_share"], Fraction(1, 4))
        self.assertEqual(support["share_product"], Fraction(3, 20))

    def test_quota(self) -> None:
        """Fill the last place uniformly across all tied attempts for that word."""
        attempts = [
            (Fraction(1, 4), True),
            (Fraction(1, 5), True),
            (Fraction(2, 10), False),
            (Fraction(1, 8), True),
        ]
        self.assertEqual(quota_credit(attempts, 2), Fraction(3, 2))
        self.assertEqual(quota_credit(attempts, 4), 3)

    def test_transfer(self) -> None:
        """Filter screened books and repeated paragraphs, retaining source ordinals."""
        blocked = "the first six words were seen"
        kept = "the next six words were new"
        rows = [
            "short",
            blocked.upper(),
            kept,
            kept.upper(),
            "a final short group of words",
        ]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "brown").mkdir()
            (root / "pg19").mkdir()
            (root / "brown/train.txt").write_text(blocked, encoding="utf-8")
            (root / "pg19/test.txt").write_text("\n".join(rows), encoding="utf-8")
            (root / "pg19/test.ids").write_text("a\n" * 4 + "b\n", encoding="utf-8")
            with (
                patch("ai.training.recursion.transfer.ROOT", root),
                patch("ai.training.recursion.transfer.excluded", return_value={"b"}),
            ):
                (case,) = paragraphs()
        self.assertEqual((case.doc, case.index), ("a", "2"))
        self.assertEqual((case.pair, case.answer), (("words", "new"), "were"))

    def test_distinct_triples(self) -> None:
        """Count all substitutions once even if several rows support them."""
        rows = {
            ("a", "a"): Counter({"x": 5}),
            ("b", "b"): Counter({"x": 3, "y": 1}),
        }
        self.assertEqual(possible(rows, {}), 3)
        self.assertEqual(possible(rows, {"a": "a", "b": "a"}), 2 * 2 * 2)

    def test_two_passes(self) -> None:
        """A second pass can admit a filler missing from the direct intersection."""
        training = (
            ["the dog slept", "the wolf slept"] * 3
            + ["dog ran home", "wolf fled home"] * 2
            + ["ran over fence"]
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "training"
            path.write_text("\n".join(training), encoding="utf-8")
            data = observe(path)

        pair = ("fled", "fence")
        first = regroup(data, {})
        second = regroup(data, first)
        self.assertEqual(first["dog"], first["wolf"])
        self.assertFalse(direct(data, pair))
        self.assertFalse(align(data.rows, {pair}, first, first)[pair])
        self.assertEqual(second["ran"], second["fled"])
        self.assertEqual(align(data.rows, {pair}, second, second)[pair], {"over": 1})
        self.assertNotIn("over", data.after["fled"])

    def test_scoring(self) -> None:
        """Ranks respect evidence order, credit ties, and count abstentions."""
        scores = rank(
            Counter(["a", "b", "c", "c", "d", "e"]), Counter({"a": 1, "f": 4})
        )
        self.assertEqual(unique(scores), {"c": (2, 0)})
        result = Results()
        for answer in "cf":
            result.record(scores, answer, new_row=False, novel=False)
        result.record({}, "a", new_row=True, novel=False)
        self.assertEqual((result.cases, result.tried), (3, 2))
        self.assertEqual((result.first, result.five), (1, 1))
        result = Results()
        ties = rank(Counter(["a", "b", "c", "d", "e", "f"]))
        self.assertFalse(unique(ties))
        result.record(ties, "d", new_row=True, novel=True)
        self.assertEqual((result.first, result.five), (1 / 6, 5 / 6))
