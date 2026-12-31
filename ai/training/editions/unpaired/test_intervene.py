# ruff: file-ignore[pytest-unittest-assertion]
"""Check the two boundaries between a discovered spelling and a revised response."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.unpaired.intervene import supporting_position
from ai.training.editions.unpaired.probe import (
    Request,
    compile_votes,
    necessary,
    recount,
)


class Interventions(unittest.TestCase):
    """Require an actual change of the permitted associations."""

    def test_required(self) -> None:
        """Removing a link must break at least one of the origin requirements."""
        links = {"jump": "leap", "frog": "toad"}
        left, right = {"jump", "frog"}, {"leap", "toad"}
        self.assertEqual(necessary(left, right, links), set(links.items()))
        self.assertFalse(necessary(left | {"a"}, right | {"a"}, links))
        self.assertEqual(necessary(left | {"leap"}, right, links), {("frog", "toad")})
        self.assertEqual(necessary(left, right | {"jump"}, links), {("frog", "toad")})

    def test_position(self) -> None:
        """Test both edges, a shifted match and the exclusive spelling rule."""
        x, y = ("a", "fox", "ran"), ("the", "red", "dog", "ran")
        path = ((2, 3),)
        self.assertEqual(supporting_position(x, y, path, ("fox", "dog")), "1 2 ran -1")
        self.assertEqual(
            supporting_position(x, y, path, ("a", "the")), "0 0 [Start] +1"
        )
        self.assertFalse(supporting_position(x, y, path, ("a", "dog")))
        self.assertFalse(supporting_position(x, (*y, "fox"), path, ("fox", "dog")))

    def test_witness(self) -> None:
        """Trace one changed phrase through two different reported openings."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "train.tsv"
            path.write_text(
                "they shall go .\tthey will depart .\n"
                "you shall walk .\tyou will walk .\n"
                "we shall go .\twe will depart .\n",
                encoding="utf-8",
            )
            first, last = recount(
                compile_votes(root), path, ["i shall go .\t", "we shall go .\twe"]
            )
            self.assertEqual(first.words, ("i", "will", "depart", ".", "[End]"))
            self.assertEqual(first.votes[0].sites, ((0, 1, 1), (2, 1, 1)))
            self.assertEqual(last.words, first.words[1:])
            self.assertEqual(last.votes[0].consumed, ("shall", "go"))

    def test_horizon(self) -> None:
        """A changed ending can preserve the first six positions."""
        words = ("a", "b", "c", "d", "e", "f", "g")
        first = (*words[:6], "t", "[End]")
        row = Request(
            0,
            0,
            "Book 1",
            ("x",),
            words,
            clear=True,
            novel=True,
            first=first,
            second=(*words, "[End]"),
            full=True,
        )
        self.assertEqual(row.kind, "gain")
        self.assertTrue(row._replace(full=False).exact(first))
        self.assertEqual(row.prompt, "x\t")


if __name__ == "__main__":
    unittest.main()
