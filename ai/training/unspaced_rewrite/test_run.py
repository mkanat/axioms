"""Check how movement observations, cut repair and scoring compose."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.rephrase.exchanges import Exchange, compare
from ai.training.unspaced_rewrite import (
    cuts,
    learn,
    paired,
    partition,
    review,
    score,
    transfer,
    write,
)
from ai.training.unspaced_rewrite.contrast import macro


def training() -> list[tuple[str, ...]]:
    """Make three frames sharing a left origin but no common final word."""
    return [
        ("we", "plan", *span, end)
        for end in ("today", "again", "soon")
        for span in (("to", "go"), ("on", "going"))
    ]


class TestPositions(unittest.TestCase):
    """Exercise the order, movement and exposure of whole or partial intervals."""

    def test_controls(self) -> None:
        """Preserve all letters, including the final short block."""
        self.assertEqual(learn.recut("a bb cdef", "mirror"), "abbc de f")
        self.assertEqual(learn.recut("a bb cdef", "three"), "abb cde f")
        self.assertEqual(learn.recut("", "mirror"), "")
        with self.assertRaises(ValueError):
            learn.recut("x", "unsupported")

    def test_extended(self) -> None:
        """Count distinct shared frames once even after duplication."""
        rows = training() * 2
        shared = learn.counts(rows)
        expected = {
            (("on", "going"), ("to", "go")): 3,
            (("plan", "on", "going"), ("plan", "to", "go")): 3,
        }
        self.assertEqual(shared, expected)
        for entry in compare(rows, shared):
            self.assertEqual((entry.frames, entry.first, entry.second), (3, 6, 6))

    def test_frames(self) -> None:
        """Require three origins and reject large or merely re-spaced columns."""
        self.assertFalse(learn.counts(training()[:4] * 10))
        rows = [
            ("we", "read", x, y, "again")
            for x in ("a", "b", "c", "d", "e")
            for y in ("one", "two", "three", "four", "five")
        ]
        self.assertFalse(learn.counts(rows))
        self.assertFalse(
            learn.counts(
                [
                    ("we", "read", *span, tail)
                    for span in (("to", "me"), ("tome",))
                    for tail in ("now", "soon", "first")
                ]
            )
        )

    def test_rate(self) -> None:
        """Distinguish raw count, exposure, case and the adjacent origin."""
        pairs = [
            (Exchange(("go",), ("walk",), 12, 100, 200, 0), False),
            (Exchange(("go",), ("run",), 8, 100, 10, 0), True),
            (Exchange(("can", "go"), ("can", "fly"), 6, 8, 9, 0), False),
        ]
        edits = write.Inventory(pairs).choose(("can", "go"))
        self.assertEqual(edits["rate"].new, ("run",))
        self.assertEqual(edits["count"].new, ("walk",))
        self.assertEqual(edits["case"].new, ("walk",))
        self.assertEqual(edits["before"].new, ("can", "fly"))
        self.assertEqual(edits["after"], edits["rate"])
        self.assertEqual(edits["mutual"], edits["rate"])

    def test_partial(self) -> None:
        """Keep exterior cuts and expose mistakes from incomplete matching."""
        inventory = write.Inventory(
            [(Exchange(("on", "ly"), ("just",), 5, 5, 7, 0), False)]
        )
        row = ("he", "only", "runs")
        options = inventory.choose(row)
        self.assertNotIn("rate", options)
        self.assertEqual(options["edges"].apply(row), ("he", "just", "runs"))
        joined = ("heonly", "runs")
        answers = inventory.choose(joined)
        self.assertNotIn("left", answers)
        self.assertEqual(answers["right"].apply(joined), ("hejust", "runs"))
        new = write.Change(2, 4, ("on", "the"))
        self.assertEqual(
            write.parse(new.write()).apply(joined), ("heon", "thely", "runs")
        )
        with self.assertRaises(ValueError):
            write.Change(0, 12, ("no",)).apply(row)

    def test_unsupervised(self) -> None:
        """Run discovery and construction without reference files or metadata."""
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            path = Path(tmp)
            (path / "train.txt").write_text(
                "".join(" ".join(row) + "\n" for row in training()), encoding="ascii"
            )
            (path / "dev.txt").write_text("I plan to go tomorrow\n", encoding="ascii")
            with patch.object(learn, "BASE", path), patch.object(learn, "WORK", path):
                src = learn.Source("inferred", "full")
                learn.save(src)
                write.run(src, "dev")
                outputs = list(review.outputs("dev", "inferred"))
                row, fields = outputs[0]
                edited = write.parse(fields["before"]).apply(row)
                self.assertEqual(edited, ("i", "plan", "on", "going", "tomorrow"))


class TestReciprocity(unittest.TestCase):
    """Check what qualifies as independent evidence for cutting again."""

    def test_positions(self) -> None:
        """Use a shared prefix or suffix in an exchanged collection."""
        changes = [
            Exchange(("gohome",), ("go", "away"), 5, 12, 10, 0),
            Exchange(("gohome",), ("come", "home"), 3, 12, 25, 0),
            Exchange(("gohome",), ("go",), 17, 20, 90, 0),
            Exchange(("we", "gohome"), ("we", "go", "away"), 4, 6, 5, 0),
        ]
        self.assertEqual(cuts.positions(changes)["gohome"], {2: 8})
        evidence = paired.panels(changes)
        self.assertEqual(evidence["both"]["gohome"], {2: 8})
        self.assertNotIn("coming", evidence["both"])

    def test_distinct_witnesses(self) -> None:
        """Require separate exchanges even if one pair contains both edges."""
        insertion = Exchange(("gohome",), ("go", "straight", "home"), 7, 10, 9, 0)
        panels = paired.panels([insertion])
        self.assertIn("gohome", panels["prefix"])
        self.assertIn("gohome", panels["suffix"])
        self.assertNotIn("gohome", panels["both"])
        same_side = [
            Exchange(("gohome",), ("go", other), 3, 9, 7, 0)
            for other in ("alone", "away")
        ]
        panels = paired.panels(same_side)
        self.assertIn("gohome", panels["twice"])
        self.assertNotIn("gohome", panels["both"])

    def test_evidence(self) -> None:
        """Require frequent free fragments and independent single letters."""
        freq = Counter({"a": 300, "new": 100, "anew": 20, "bed": 5, "be": 14, "d": 80})
        strength = {"anew": Counter({1: 4}), "bed": Counter({2: 16})}
        answers = cuts.choices(strength, freq, {"d"}, Counter())
        self.assertEqual(answers["raw"], {"anew": 1, "bed": 2})
        self.assertEqual(answers["short"], {"anew": 1})
        self.assertEqual(answers["once"], {"bed": 2})
        self.assertFalse(answers["again"])
        observed = cuts.choices(strength, freq, {"a", "d"}, Counter())
        self.assertEqual(observed["again"], {"anew": 1})
        self.assertFalse(observed["adjacent"])

    def test_once(self) -> None:
        """Preserve case and never cascade decisions inside one token."""
        self.assertEqual(
            tuple(cuts.revised(("CanWeGo", "now"), {"canwego": 5, "canwe": 3})),
            ("CanWe", "Go", "now"),
        )

    def test_transfer(self) -> None:
        """Require both free parts locally even for a strong transferred vote."""
        observed = [(Exchange(("gohome",), ("go", "away"), 7, 9, 10, 0), False)]
        local = [("gohome",), ("go",), ("go",), ("go",)]
        with patch.object(transfer, "read", return_value=observed):
            with patch.object(learn.Source, "rows", return_value=local):
                self.assertFalse(transfer.adapt("full", "structured"))
            with patch.object(
                learn.Source, "rows", return_value=[*local, *(3 * [("home",)])]
            ):
                self.assertEqual(transfer.adapt("full", "structured"), {"gohome": 2})


class TestReferences(unittest.TestCase):
    """Separate whole letters, original words and group-level evidence."""

    @staticmethod
    def row(text: str, author: str = "CK") -> score.Reference:
        """Make a simple alphabetic test case."""
        words = tuple(text.split())
        return score.Reference(1, author, 1, words, words, "".join(words))

    def test_taxonomy(self) -> None:
        """Recognize optional text, name controls and nested contrasts."""
        a = self.row("we see kids today", "a")
        b = self.row("we see children today", "b")
        self.assertEqual(
            set(score.categories(a, b)),
            {"all", "remaining", "exchange", "distinct", "far", "cross", "unplanned"},
        )
        self.assertEqual(
            list(score.categories(a, self.row("we see that kids today"))),
            ["all", "that"],
        )
        self.assertFalse(list(score.categories(a, self.row("wesee kids today"))))
        self.assertNotIn("distinct", score.categories(a, self.row("we see kid today")))

    def test_echoes(self) -> None:
        """Exclude either endpoint when one original word suffices for a match."""
        truth = {
            1: self.row("we like apples"),
            2: self.row("we enjoy apples"),
            3: self.row("we love fruit"),
        }
        labels = {
            1: {"D_far": {2, 3}},
            2: {"D_far": {1, 3}},
            3: {"D_far": {1, 2}},
        }
        seen = [("welike", "apples"), ("we", "enjoy", "pears")]
        with patch.object(learn.Source, "rows", return_value=iter(seen)):
            score.filter_echoes(truth, labels)
        self.assertNotIn("D_fresh", labels[1])
        self.assertEqual(labels[2]["D_fresh"], {3})
        self.assertNotIn("D_distant", labels[2])
        self.assertNotIn("D_distant", labels[3])

    def test_lengths(self) -> None:
        """Match the histogram of letters after punctuation and case removal."""
        data = [
            (10, "CK", b"A .\n"),
            (11, "x", b"a\n"),
            (12, "CK", b"it\n"),
            (13, "y", b"I do.\n"),
        ]
        with patch.object(partition, "inputs", return_value=data):
            selection = partition.select()
        self.assertEqual(len(selection), 2)
        self.assertNotIn(12, selection)
        self.assertIn(13, selection)

    def test_weighting(self) -> None:
        """Give each represented family one vote including those with no hits."""
        self.assertEqual(macro(Counter({1: 20}), Counter({1: 20, 2: 1})), 0.5)
        self.assertEqual(score.spelling("abcz", ("a", "def", "z")), ("bc", "def"))

    def test_prompts(self) -> None:
        """Require plain words in the blind sample, allowing apostrophes."""
        self.assertTrue(review.valid(("we", "don't", "want", "to", "go", ".")))
        self.assertFalse(review.valid(("we", "go", ".")))
        self.assertFalse(review.valid(("we", "want", "to", "buy", "17", ".")))


if __name__ == "__main__":
    unittest.main()
