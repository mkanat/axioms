"""Check direct lookup, clipping, source selection and generated realignment."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.completion.index import build
from ai.training.parallel.articles.literal.test_run import align, expected
from ai.training.parallel.articles.live.direct import MAX_SUFFIX, WORK, indexed
from ai.training.parallel.articles.origins import END
from ai.training.parallel.articles.propose import horizon
from ai.training.parallel.articles.suggest import suggest, view

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.live.direct import Answer

PARTS = (
    (
        "North of Lake Vale there are two large hills and three smaller peaks .",
        "One two three A B C short",
        "One two three A B C second",
        "Test repeated word here A test repeated word here B",
        "Straße across the way .",
        "The dog jumped over the fence .",
        "The dog jumped over the tall white fence .",
        "",
    ),
    (
        "Local codes differ in this shard .",
        "West of Lake Vale there are two large hills and three smaller peaks .",
        "distant B C first",
        "One two three A B C short",
        "This is a test repeated word here C",
        "Across the way stands a tree .",
        "The dog jumped over a low wall .",
        "A B",
    ),
)


class Interactive(unittest.TestCase):
    """Compare every observed prefix with direct enumeration on artificial articles."""

    def check_one(self, rows: list[Row], opening: Row, result: Answer) -> None:
        """Include all greedy counts and the first whole witness in the comparison."""
        self.assertEqual(
            (result.width, " ".join(result.greedy), " ".join(result.whole)),
            expected(rows, opening, MAX_SUFFIX),
        )
        if not result.width:
            return
        for i, step in enumerate(result.steps):
            width, terms = align(rows, opening + result.greedy[:i], MAX_SUFFIX)
            support = Counter(y[0] for y in terms)
            self.assertEqual(
                tuple(step), (width, support[result.greedy[i]], len(terms))
            )
        width = result.width
        witnesses = [
            (r, k)
            for r, x in enumerate(rows)
            for k in range(width, len(x) + 1)
            if x[k - width : k] == opening[-width:] and horizon(x[k:]) == result.whole
        ]
        self.assertEqual(result.support, len(witnesses))
        self.assertEqual((result.row, result.cut), witnesses[0])

    def test_direct(self) -> None:
        """Spill frequently to test exact grouping across temporary files."""
        WORK.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=WORK) as d:
            root = Path(d)
            indices = []
            for j, part in enumerate(PARTS):
                source = root / f"part{j}"
                source.write_text("\n".join(part) + "\n", encoding="utf-8")
                target = root / f"index{j}"
                build(source, target)
                indices.append(target)
            rows = [tuple(x.casefold().split()) for x in chain.from_iterable(PARTS)]
            openings = {x[:i] for x in rows for i in range(1, len(x) + 1)}
            openings.update(
                {
                    ("unknown",),
                    ("unknown", "the"),
                    ("unknown", "a", "b"),
                    ("a", "b", "c"),
                }
            )
            queries = sorted(openings)
            for start, reply in zip(
                queries, indexed(queries, indices, block=1), strict=True
            ):
                self.check_one(rows, start, reply)

    def test_broader(self) -> None:
        """Check the last-three rule separately from the other visible criteria."""
        x = suggest("We go to the coast.\nThey go to the", broader=True)
        self.assertEqual(x["agreement"], "coast . " + END)
        self.assertFalse(x["recurrence"])
        self.assertFalse(x["ordered"])
        y = suggest(
            "The train will travel toward the mountains.\nThe bus will travel toward the",
            broader=True,
        )
        self.assertFalse(y["recurrence"])
        self.assertTrue(y["ordered"])

    def test_inactive(self) -> None:
        """Leave the direct answer untouched when there is no earlier row."""
        response = {"whole12": "unchanged", "greedy12": "different"}
        with patch(
            "ai.training.parallel.articles.suggest.display", return_value=response
        ):
            result = suggest("Only the current opening", direct=True, training=True)
        for label in ("confirmed", "together"):
            self.assertEqual(view(result, label), "unchanged")

    def test_feedback(self) -> None:
        """Demonstrate recruitment of a second earlier row by an emitted word."""
        x = suggest(
            "A road from Vale will end at Vale station.\nA branch can end at Bayside central square.\nA road from Bayside will end at",
            feedback=True,
        )
        self.assertEqual(view(x, "through_end"), "Bayside station . " + END)
        self.assertEqual(view(x, "one_again"), "Bayside central square . " + END)

    def test_partial_repeat(self) -> None:
        """The second Mass in an equal-width difference can recur alone."""
        x = suggest(
            "A note by Lee Wong became popular in June. Wong wrote it.\n"
            "A note by Rae Smith became popular in June."
        )
        for rule in ("copy", "reuse", "single"):
            self.assertEqual(view(x, rule), "Wong wrote it . " + END)
        self.assertEqual(view(x, "split"), "Smith wrote it . " + END)


if __name__ == "__main__":
    unittest.main()
