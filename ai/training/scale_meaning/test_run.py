"""Verify witness selection, distinct Mass counts and reciprocal decisions."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import combinations, pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.scale_meaning import run
from ai.training.scale_meaning.age import examine, inventories, origin_check
from ai.training.scale_meaning.books import Index, paragraphs
from ai.training.scale_meaning.sampling import proposals
from ai.training.scale_meaning.transfer import Hole, Positions, exhaustive, predictor


class AlignmentTests(unittest.TestCase):
    """Verify exact comparisons on small inventories."""

    def test_halves(self) -> None:
        """One article cannot corroborate itself, and reversal matters."""
        a = run.align([(0, "a", "b", "c", "d")])
        b = run.align([(1, "a", "b", "c", "d")])
        reverse = run.align([(1, "d", "c", "b", "a")])
        self.assertEqual(run.compare(a, a, None)["Both"], 0)
        self.assertEqual(run.compare(a, a, None)["Pooled"], 1)
        self.assertEqual(run.compare(a, b, None)["Both"], 1)
        scores = run.compare(a, b, {("b", "c")})
        self.assertEqual(scores["Both"], scores["Narrow"] + scores["Wide"])
        self.assertEqual(scores, run.compare(b, a, {("b", "c")}))
        self.assertEqual(run.compare(a, reverse, None)["Both"], 0)
        self.assertEqual(run.compare(a, reverse, None)["Mirror"], 1)

    def test_joint(self) -> None:
        """Each arm can match separately when no two-origin observation does."""
        a = run.align([(0, "", "a", "b", ""), (0, "", "c", "d", "")])
        b = run.align([(1, "", "a", "d", ""), (1, "", "c", "b", "")])
        self.assertEqual(run.compare(a, b, None)["Single"], 1)
        self.assertEqual(run.compare(a, b, None)["Both"], 0)
        self.assertEqual(a["Rotate"][0], b["Both"][1])

    def test_width(self) -> None:
        """Count distinct occupants, including words outside the probe set."""
        data: dict[str, list[run.Window]] = {
            "0": [(0, "", "l", "r", "")],
            "1": [(1, "", "l", "r", "")],
        }
        for width in (run.LIMIT, run.LIMIT + 1):
            observations = [(i % 2, ["l", str(i), "r"]) for i in range(width)] * 2
            with patch.object(run, "corpus", return_value=iter(observations)):
                self.assertEqual(("l", "r") in run.narrow(data), width <= run.LIMIT)

    def test_pairing(self) -> None:
        """Equate all four by the rarest count. Require all eight strict wins."""
        a: run.Window = (0, "", "l", "r", "")
        b: run.Window = (1, "", "p", "q", "")
        c: run.Window = (1, "", "t", "u", "")
        # k = 1. Against a, three of four singleton subsets have intersection
        # and union sizes 1 and 1. The fourth contributes 0 and 2.
        rows = [[a, a, a, c], [a, a], [b], [b, b]]
        scores = run.equal_pairs(rows)
        self.assertEqual(scores[(0, 1)]["PooledBoth"], Fraction(1, 2))
        self.assertEqual(scores[(0, 1)]["EqualBoth"], Fraction(3, 5))
        self.assertEqual(scores[(0, 1)]["EqualSingle"], Fraction(6, 10))
        self.assertEqual(run.strict_pairing(scores, "EqualBoth"), 1)
        for i in (2, 3):
            flipped = rows.copy()
            flipped[1], flipped[i] = flipped[i], flipped[1]
            self.assertEqual(
                run.strict_pairing(run.equal_pairs(flipped), "EqualBoth"), i
            )
        rows[0] = [a, b]
        self.assertEqual(run.strict_pairing(run.equal_pairs(rows), "EqualBoth"), 0)

    def test_mass(self) -> None:
        """An exact central Mass can still use case-folded origins."""
        with TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "train.txt").write_text("L X r\nl x R\n", encoding="utf-8")
            (directory / "train.ids").write_text("one\ntwo\n", encoding="utf-8")
            with patch.object(run, "SOURCE", directory):
                folded, _ = run.collect({"x"})
                exact, _ = run.collect({"x"}, exact=True)
                with redirect_stdout(StringIO()):
                    distinct, _ = run.collect({"x"}, deduplicate=True)
        self.assertEqual(folded["x"], distinct["x"] + exact["x"])
        self.assertEqual(exact["x"][0][2:4], ("l", "r"))

    def test_checkpoint(self) -> None:
        """Streaming preserves order and edge observations across checkpoints."""
        with TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "train.txt").write_text(
                "left X right\nx l x\na b x c d\nx\n", encoding="utf-8"
            )
            (folder / "train.ids").write_text(
                "one\none\ntwo\nthree\n", encoding="utf-8"
            )
            index = Index(folder, {"x", "y"})
            stages = index.scan(folder, (2, 9))
            self.assertEqual(next(stages), 6)
            self.assertEqual(len(index.books), 1)
            self.assertEqual(index.read("y", list(index.codes)), [])
            first = index.read("x", list(index.codes))
            self.assertEqual(
                [(r[2], r[3]) for r in first], [("left", "right"), ("", "l"), ("l", "")]
            )
            self.assertEqual(list(stages), [11, 12])
            total = index.read("x", list(index.codes))
            self.assertEqual(total[:3], first)
            self.assertEqual([(r[2], r[3]) for r in total[3:]], [("b", "c"), ("", "")])
            self.assertEqual([r[0] for r in total[3:]], index.books[1:])

    def test_duplicates(self) -> None:
        """Hash collisions must leave unrelated PG paragraphs untouched."""
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "train.txt"
            path.write_text("a É\nb e\nA é\nB E\n", encoding="utf-8")
            with (
                patch(
                    "ai.training.scale_meaning.books.hash", return_value=-1, create=True
                ),
                redirect_stdout(StringIO()),
            ):
                result = list(paragraphs(path, deduplicate=True, slots=4))
            self.assertEqual(result, ["a é\n", "b e\n", "", ""])

    def test_sampling(self) -> None:
        """Proposals depend only on indices, groups and sampling seed."""
        holes = [Hole(str(i), ("x", str(i)), str(20 - i)) for i in range(10)]
        targets = [("-", "x")] * 6 + [("+", "y")] * 4
        with patch(
            "ai.training.scale_meaning.sampling.old_key", side_effect=AssertionError
        ):
            order = list(proposals(holes, targets, design="priority", seed=0))
            changed = list(proposals(holes[::-1], targets, design="priority", seed=0))
            once = list(proposals(holes, targets, design="once", seed=1))
        self.assertEqual(order, changed)
        self.assertCountEqual(
            [tuple(sorted(p)) for p in order],
            [
                p
                for p in combinations(range(len(holes)), 2)
                if targets[p[0]] == targets[p[1]]
            ],
        )
        self.assertCountEqual([i for p in once for i in p], range(len(holes)))
        self.assertTrue(all(targets[i] == targets[j] for i, j in once))

    def test_transfer(self) -> None:
        """A common left origin cannot break the tie, but witnesses can."""
        f, g = ("a", "b"), ("a", "d")
        small = {("e", "f"), ("g", "h")}
        data: dict[str, list[run.Window]] = {
            "x": [(0, "", "a", "u", ""), (0, "", "e", "f", "")],
            "y": [(0, "", "a", "v", ""), (0, "", "g", "h", "")],
            "p": [(1, "", "a", "b", ""), (1, "", "e", "f", "")],
            "q": [(1, "", "a", "d", ""), (1, "", "g", "h", "")],
        }
        pos = Positions(data, {f, g})
        holes = [Hole("1", f, "x"), Hole("2", g, "y")]
        self.assertEqual(pos.match(holes, sparse=False), (0, []))
        self.assertEqual(len(pos.match(holes, sparse=True)[1]), 1)
        self.assertFalse(pos.match([holes[0], Hole("1", g, "y")], sparse=True)[1])
        self.assertFalse(pos.match([holes[0], Hole("2", g, "q")], sparse=True)[1])
        predict = predictor(pos, small)
        votes = predict(f, g, "x", "y")
        self.assertEqual(votes["Columns"], 0)
        self.assertEqual(votes["Narrow candidates"], 1)
        self.assertEqual(votes["Both occupants"], 1)
        self.assertEqual(votes["Both strict"], 1)
        negative = {k: -v for k, v in votes.items()}
        self.assertEqual(predict(f, g, "y", "x"), negative)
        self.assertEqual(predict(g, f, "x", "y"), negative)

    def test_exhaustive(self) -> None:
        """The middle edge of a four-triple path has less weight per triple."""
        f, g, h = ("a", "b"), ("a", "c"), ("a", "d")
        holes = [
            Hole("1", f, "w"),
            Hole("2", g, "x"),
            Hole("1", h, "y"),
            Hole("2", f, "z"),
        ]
        data: dict[str, list[run.Window]] = {
            w: [(0, "", "a", "other", "")] for w in "wxyz"
        }
        data["p"] = [(0, "", "a", w, "") for w in "bcd"]
        pos = Positions(data, {f, g, h})
        _, pairs = pos.match(holes, sparse=True, design="all")
        self.assertEqual(pairs, list(pairwise(holes)))
        output = StringIO()
        with (
            patch("ai.training.scale_meaning.transfer.predictor") as fake,
            redirect_stdout(output),
        ):
            fake.return_value.side_effect = [{"Vote": 1}, {"Vote": -1}, {"Vote": 1}]
            exhaustive(pos, holes, set(), sparse=True)
        self.assertIn("Vote 2/1/0 66.7% by triple 75.0%", output.getvalue())

    def test_age(self) -> None:
        """Both outside positions of a Collection can support a single Mass."""
        data: dict[str, list[run.Window]] = {
            "x": [(0, "l", "young", "r", ""), (1, "p", "old", "q", "")],
            "y": [(2, "", "l", "r", "")],
            "foil": [(2, "", "p", "q", "")],
            "young": [(0, "", "l", "x", "r")],
        }
        rows = inventories(data)
        self.assertEqual(rows["young x"].joint, rows["y"].joint)
        answers = {
            (task, method): answer
            for task, method, answer in examine(rows, "x", "y", "foil", trace=False)
        }
        self.assertEqual(answers[("Age", "EqualBoth")], 1)
        self.assertEqual(answers[("Base", "EqualBoth")], 0)
        self.assertEqual(answers[("Collection", "EqualBoth")], 1)
        self.assertIsNone(answers[("Direction", "EqualBoth")])
        self.assertEqual(answers[("Alone", "Precedes")], -1)
        output = StringIO()
        with redirect_stdout(output):
            origin_check(rows, [["x", "y", "x", "y"]])
        self.assertIn("Origin - young 0/2/0", output.getvalue())
        self.assertIn("Origin + young 0/0/2", output.getvalue())
