"""Exercise the positional rules on artificial Masses without a corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.boundaries.evaluate import novelty, position
from ai.training.boundaries.run import (
    EMPTY,
    LIMIT,
    Boundary,
    Positions,
    Span,
    predictions,
)
from ai.training.boundaries.transfer import (
    FIRST,
    LAST,
    context,
    observe,
    project,
    trials,
    winners,
)
from ai.training.completion.index import Index, build

RULE = Boundary("p", frozenset({"v", ","}))


class BoundariesTest(unittest.TestCase):
    """Check the opening, its right edge and the audit of its full text."""

    def test_columns(self) -> None:
        """Repeated use adds no new neighbor and End counts once."""
        rows = ["a v z", "a v z", "b v z", "c v z", "d v z", "a", "e f"]
        table = Positions.observe(row.split() for row in rows)
        self.assertEqual(table.counts["v"], 5)
        self.assertEqual(table.difference("v"), 3)
        self.assertEqual(table.right["f"], {""})
        self.assertEqual(table.ranked(1), ["v"])
        shifted = Positions.observe((row.split() for row in rows), shift=1)
        self.assertNotIn("v", shifted.counts)

    def test_first_break(self) -> None:
        """Preserve Mass on output. Compare an independent capitalization cut."""
        words = ["P", "Tal", "mo", "Ria", "V", "z", ",", "q"]
        spans = predictions(words, {"edge": RULE})
        self.assertEqual(spans["edge"].text(words), "Tal mo Ria")
        self.assertEqual(spans["case"].text(words), "Tal")
        self.assertEqual(spans["first"].text(words), "P")
        self.assertEqual(RULE.find(["m", ",", "n", "v"]), Span(0, 1))

    def test_cap(self) -> None:
        """Count the limit after dropping a common opener."""
        row = ["p"] + ["x"] * LIMIT
        self.assertEqual(RULE.find([*row, "v"]), Span(1, LIMIT + 1))
        self.assertEqual(RULE.find([*row, "x", "v"]), EMPTY)
        spans = predictions(["P"], {"edge": RULE})
        self.assertEqual(spans["edge"], EMPTY)
        self.assertEqual(spans["fallback"], Span(0, 1))

    def test_audit(self) -> None:
        """Distinguish absent Collections, unseen Masses and shifted starts."""
        self.assertEqual(position(["a", "a", "b"], ["a", "b"]), 2)
        self.assertEqual(position(["a", "a", "b"], ["b", "a"]), 0)
        with TemporaryDirectory() as folder:
            path = Path(folder)
            source = path / "rows"
            source.write_text("a b c d\ne f g\n", encoding="utf-8")
            with redirect_stdout(StringIO()):
                build(source, path / "index")
            table = Index(path / "index")
            self.assertEqual(novelty(table, ["a", "b", "c", "d"]), "seen")
            self.assertEqual(novelty(table, ["c", "d", "e", "f"]), "new Collection")
            self.assertEqual(novelty(table, ["c", "h"]), "new Mass")


class TransferTest(unittest.TestCase):
    """Require a visible origin and withhold every Mass beyond the stop."""

    def test_prefix(self) -> None:
        """Discard final stops. A pivot in the hidden suffix supplies no edge."""
        lines = [b"a !", b"b c ! X v z .", b"q r s", b"! T ! z"]
        self.assertEqual(list(trials(lines, "!")), [(1, ["b", "c"], "x"), (3, [], "t")])
        self.assertEqual(context(["b", "c"], RULE).keys["edge"], ())

    def test_movement(self) -> None:
        """Carry a varying last Mass across two aligned rows to a third."""
        lines = [b"A B v z y q r s ! B", b"C D v z y q r s ! D"]
        columns = observe(lines, RULE, "!")
        ctx = context(["E", "F", "v", "z", "y", "q", "r", "s"], RULE)
        guesses = winners(ctx, columns, "fallback")
        self.assertEqual(guesses["edge"], ("b", 2))
        self.assertEqual(guesses["edge+end"], ("b", 2))
        self.assertEqual(guesses["move"], ("f", 2))
        self.assertEqual(guesses["start"], ("fallback", 0))
        unknown = context(["E", "F", "v", "x", "x", "q", "r", "s"], RULE)
        self.assertEqual(winners(unknown, columns, "fallback")["edge+end"], ("b", 0))

    def test_merge(self) -> None:
        """Combine coincident projected and literal witnesses only once."""
        ctx = context(["A", "v", "z", "y"], RULE)
        counts = Counter({FIRST: 1, LAST: 2, "a": 3})
        self.assertEqual(project(counts, ctx), {"a": 6})
        self.assertEqual(counts[FIRST], 1)
