"""Small alignments whose evidence and expected tie credits are known."""

# ruff: file-ignore[pytest-unittest-assertion]  # These checks run with unittest.
from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.recursion.run import (
    Results,
    align,
    direct,
    observe,
    rank,
    regroup,
    unique,
)
from ai.training.recursion.stability import possible, project, select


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
