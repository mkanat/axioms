"""Check the prompt rules independently of any downloaded corpus."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from fractions import Fraction
from itertools import combinations, permutations

from ai.training.relations.checks import checks, inside, ordinal, segments
from ai.training.relations.inverse import retrieve
from ai.training.relations.run import demos, parse, rotate
from ai.training.relations.score import Counts, credit, panels
from ai.training.relations.transfer import (
    align,
    cells,
    form,
    intervals,
    predict,
    subsets,
)


class TransferTest(unittest.TestCase):
    """Check that the examples supply the positions and the query supplies the Masses."""

    def test_direction(self) -> None:
        """Holding the middle fixed gives a tie if the signs are removed."""
        for left, middle, right in permutations(("A", "B", "C")):
            pages = {"old": ("before", middle, "after")}
            examples = [("old", "before")]
            table = align(pages, examples)
            output = predict((left, middle, right), table, table, examples)
            self.assertEqual(output["signed"], [left])
            self.assertEqual(output["reflected"], [right])
            self.assertEqual(output["unsigned"], sorted((left, right)))

    def test_same_form(self) -> None:
        """Change only the prompt answers. Keep the same article and names."""
        old = {"T": ("with", "Blue", "beside", "Red", ".")}
        query = ("with", "Pink", "beside", "Black", ".")
        for answer, expected in (("Blue", "Pink"), ("Red", "Black")):
            examples = [("T", answer)]
            table = align(old, examples)
            result = predict(query, table, table, examples)
            self.assertEqual(result["form"], [expected])
            self.assertEqual(result["copy"], [answer])
            self.assertEqual(result["first"], ["Pink"])

    def test_collection(self) -> None:
        """Vary width while keeping the positions outside the Collection fixed."""
        row = ("came", "from", "New", "East", "Bay", ".")
        self.assertEqual(cells(row, 2, 5), {(-2, "came"), (-1, "from"), (1, ".")})
        self.assertIn((-2, "came from"), intervals(row, 2, 5))
        examples = [("A", "West Bay")]
        table = align({"A": ("came", "from", "West", "Bay", ".")}, examples)
        output = predict(row, table, table, examples)
        self.assertEqual(output["signed"], ["New East Bay"])
        self.assertNotEqual(output["form"], output["signed"])

    def test_repeat(self) -> None:
        """Count each example at most once per cell, even with two copies."""
        examples = [("X", "a"), ("missing", "b")]
        table = align({"X": ("by", "a", "by", "a")}, examples)
        self.assertEqual(table.positions[(-1, "by")], 1)
        self.assertEqual(table.distances[(1, "by")], 1)
        self.assertEqual(table.examples[1], set())
        self.assertEqual(predict((), table, table, examples)["signed"], [])

    def test_rank(self) -> None:
        """Removing unmatching forms leaves the second number in each row."""
        pages = {"A": ("11", "n", "22"), "Q": ("a", "33", "b", "n", "44")}
        self.assertEqual(ordinal(pages, [("A", "22")], ["Q"]), {"Q": ["44"]})

    def test_order_and_sizes(self) -> None:
        """Reordering complete rows is different from reassigning their answers."""
        pages = {"A": ("p", "a"), "B": ("p", "b"), "C": ("c", "p"), "D": ("p", "d")}
        pairs = [(key, key.lower()) for key in pages]
        query = ("L", "p", "R")
        table = align(pages, pairs)
        for order in permutations(pairs):
            example = list(order)
            choices = predict(
                query, align(pages, example), align(pages, rotate(example)), example
            )
            self.assertEqual(choices["signed"], ["R"])
            self.assertEqual(choices["rotated"], [])
        observed = []
        for size in (1, 2, 4):
            for group in combinations(pairs, size):
                sample = list(group)
                choices = predict(query, align(pages, sample), table, sample)
                observed.append((size, choices["signed"]))
        self.assertEqual(list(subsets(query, table)), observed)

    def test_letters(self) -> None:
        """The visible example licenses a cut, including its direction."""
        pages = {"sample": ("a", "12xy", "b")}
        examples = [("sample", "12")]
        expanded, cuts = inside(pages, examples)
        self.assertEqual(list(segments("34ab", cuts)), [("34", True)])
        self.assertEqual(list(segments("34a", cuts)), [("34", False)])
        self.assertFalse(list(segments("ab34", cuts)))
        result = checks(
            "target", ("a", "34c", "b"), align(pages, examples), expanded, cuts
        )
        self.assertEqual(result["fixed"], [])
        self.assertEqual(result["inside"], ["34"])
        self.assertEqual(form(("Name", "12", ".")), ("A", "00", "."))

    def test_inverse(self) -> None:
        """Find the strongest matching page without an answer inventory."""
        table = align({"A": ("p", "a", "q")}, [("A", "a")])
        rows = [("other", "q b p b"), ("correct", "p b q"), ("absent", "p c q")]
        search = retrieve({"b": table}, rows)["b"]
        self.assertEqual(search.pages, 2)
        self.assertEqual(search.best["signed"].answers, {"correct"})
        self.assertEqual(search.best["frequency"].answers, {"other"})

    def test_credit(self) -> None:
        """Give exact partial credit but require unique answers for paired success."""
        self.assertEqual(credit("a", []), 0)
        self.assertEqual(credit("a", ["a", "b", "c"]), Fraction(1, 3))
        counts = Counts()
        counts.pair(["a"], ["b", "c"], "a", "b")
        self.assertEqual(counts.both, 0)

    def test_panel(self) -> None:
        """Check the two disjoint panels and the explicit row delimiters."""
        self.assertEqual(parse("X = Old Name|Y ="), ([("X", "Old Name")], "Y"))
        self.assertEqual(demos("people", "first"), demos("composers", "first"))
        subjects = [
            r["title"]
            for study in ("original", "people")
            for _, group in panels(study)
            for r in group
        ]
        self.assertEqual(len(set(subjects)), 180)
