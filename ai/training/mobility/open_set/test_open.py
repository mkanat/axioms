"""Check open generation, weighting, ballots and confidence bounds."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from . import generate
from .generate import Gap, Matrix, agreement, digest
from .review import table
from .sample import display
from .score import Group, lower, summarize


class OpenTests(unittest.TestCase):
    """Check the saved judgments and small hand-worked examples."""

    def test_relation(self) -> None:
        """The two witnesses to one frame do not give two votes."""
        self.assertEqual(agreement([{"a", "b", "c"}, {"c", "d"}], {"a", "b"}), 1)

    def test_no_answer(self) -> None:
        """An unseen center cannot be copied. Distinct documents count once each."""
        q = Gap("held", "a", 2, ["a", "b", "missing", "c", "d"], ("a", "b", "c", "d"))
        with (
            TemporaryDirectory() as tmp,
            patch.object(generate, "WORK", Path(tmp)),
            patch.object(generate, "gaps", return_value={1: q}),
        ):
            m = Matrix()
            for doc in ["p", "p", "q"]:
                m.add(doc, ["a", "b", "cat", "c", "d"])
            for line in [
                "a b dog",
                "dog c d",
                "this dog sleeps",
                "this cat sleeps",
                "this fish sleeps",
            ]:
                m.add("x", line.split())
            m.export("toy")
            self.assertEqual(
                (Path(tmp) / "toy.tsv").read_text().splitlines(),
                ["1\tcat\t2\t-1\t1", "1\tdog\t0\t1\t0"],
            )

    def test_weight(self) -> None:
        """Exact originals and abstaining gaps stay outside the sample draw."""
        groups = [
            Group({0}, {0}, 100, Counter(P=1, F=1)),
            Group({0}, set(), 1, Counter(P=1)),
        ]
        with patch(
            "ai.training.mobility.open_set.score.gaps",
            return_value={0: Gap("x", "a", 0, [], ())},
        ):
            self.assertEqual(summarize(groups)[:8], [1, 1, 102, 1, 3, 51, 50, 0])

    def test_bounds(self) -> None:
        """With five draws out of ten, all five passing excludes six successes."""
        self.assertEqual(lower(10, 5, 5, 1), 7)
        self.assertEqual(lower(10, 10, 8, 1), 8)
        self.assertEqual(lower(10, 5, 0, 1), 0)
        self.assertLessEqual(lower(100, 60, 58, 4), lower(100, 60, 58, 1))

    def test_votes(self) -> None:
        """Only splits go to the lead. Every sampled context has one final grade."""
        votes = table("votes.tsv")
        draw = table("draw.tsv")
        self.assertEqual(len(votes), 5466)
        self.assertEqual(len(draw), 5955)
        self.assertEqual({r["id"] for r in votes}, {r["id"] for r in draw})
        for r in votes:
            if r["a"] == r["b"]:
                self.assertEqual(r["a"], r["final"])
        if not (generate.BASE / "brown/test.tsv").exists():
            return
        for r in draw:
            self.assertEqual(digest(display(int(r["gap"]), r["word"]))[:16], r["id"])

    def test_census(self) -> None:
        """Every included set is complete and every alternative reviewed."""
        known = {
            r["id"]: r["final"]
            for name in ("votes.tsv", "cvotes.tsv")
            for r in table(name)
        }
        members = table("members.tsv")
        widths = Counter((r["size"], r["gap"]) for r in members)
        self.assertEqual(len(known), 5466 + 1199)
        for r in members:
            self.assertEqual(widths[(r["size"], r["gap"])], int(r["width"]))
            self.assertLessEqual(int(r["width"]), 50)
            self.assertEqual(r["grade"], "E" if r["id"] == "exact" else known[r["id"]])
