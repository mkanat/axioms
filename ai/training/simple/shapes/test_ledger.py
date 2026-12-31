# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test abstention, subset selection, query order and independently issued decisions."""

from __future__ import annotations

import hashlib
import io
import shutil
import subprocess
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.certain import punctuation, spelling
from ai.training.simple.shapes.extend import learn
from ai.training.simple.shapes.fast import Inventory, compile_writer, write_lines
from ai.training.simple.shapes.observe import Material, load, scan
from ai.training.simple.shapes.outcomes import Knowledge, Measure, Slices, frame
from ai.training.simple.shapes.repetition import digest
from ai.training.simple.shapes.rows import Query
from ai.training.simple.shapes.score import Study
from ai.training.simple.shapes.sheet import Trial, check, page, receive
from ai.training.simple.shapes.test_shapes import ONE, TWO, populate
from ai.training.simple.shapes.write import Writer

EMPTY = Material(".", (), frozenset({"a", "is", "it", "in", "the"}))


def example() -> Trial:
    """Use an exact reference and controls that abstain in both directions."""
    p = page("key", ((ONE,), (TWO[:4], TWO[5:])), ".", clean=True, authored=False)
    split = Move(4, 4, TWO[4:7])
    return Trial(
        p,
        {"move": split, "keep": None},
        {"move": split.inverse(ONE), "keep": None},
        p.placements("."),
    )


class TestScoring(unittest.TestCase):
    """Ensure that denominators, controls and positions survive independent scoring."""

    def test_exact(self) -> None:
        """Check exact local wording, support, novelty and joint outcomes."""
        trial = example()
        k = Knowledge(EMPTY, set())
        run = Study(k, ("move", "keep"))
        sets = run.record(trial)
        self.assertTrue(
            {"new_units", "unseen_both", "fresh_complete", "separated"} <= sets
        )
        self.assertEqual(run.both.rows["move"]["exact"], 1)
        self.assertEqual(run.both.rows["keep"]["whole"], 0)
        self.assertEqual(run.split.rows["move"]["added"], 1)
        self.assertEqual(run.join.rows["move"]["added"], 0)
        self.assertEqual(run.both.rows["move"]["added"], 1)
        self.assertEqual(run.both.rows["move"]["dropped"], 1)
        self.assertFalse("distinct_frames" in run.record(trial))
        self.assertEqual(run.split.rows["move"]["exact"], 3)

    def test_reuse(self) -> None:
        """An extended frame or a single known component disqualifies strict novelty."""
        trial = example()
        move = trial.split_answers["move"]
        if move is None:
            self.fail("Missing example move")
        k = Knowledge(EMPTY, {digest(TWO[:4])})
        sets = Slices(k).aligned(trial, move)
        self.assertIn("fresh", sets)
        self.assertNotIn("new_units", sets)
        k.units.clear()
        k.unpaired.add(frame(ONE, move))
        sets = Slices(k).aligned(trial, move)
        self.assertIn("frame_new", sets)
        self.assertIn("new_units", sets)
        self.assertNotIn("unseen_both", sets)

    def test_missing(self) -> None:
        """A missing other unit is a miss, even for a supplied rendering that agrees."""
        p = page("0", ((ONE,), (ONE,)), ".", clean=True, authored=False)
        trial = Trial(p, {"keep": None}, {}, ())
        outcome = Measure(trial, Knowledge(EMPTY, set()), split=True).evaluate(None)
        self.assertEqual(
            (outcome.total, outcome.acted, outcome.whole, outcome.first), (1, 0, 0, 1)
        )
        self.assertTrue(p.issue_one)
        self.assertFalse(p.issue_two)
        self.assertIsNone(p.two)

    def test_control(self) -> None:
        """Removing a mark alone cannot delete other supplied words."""
        proposed = Move(4, 7, ())
        m = punctuation(TWO, proposed, ".", split=False)
        self.assertEqual(m, Move(4, 5, ()))
        self.assertNotEqual(
            spelling(("rare", "rare"), EMPTY.frequent),
            spelling(("rare",), EMPTY.frequent),
        )
        self.assertNotEqual(
            spelling(("12",), EMPTY.frequent), spelling(("21",), EMPTY.frequent)
        )

    def test_tampering(self) -> None:
        """Bind the manifest to the exact table, then check question and count."""
        with TemporaryDirectory() as temp:
            base = Path(temp)
            path, manifest = base / "answers", base / "seal"
            path.write_bytes(b"ok")
            h = hashlib.sha256(b"ok").hexdigest()
            manifest.write_text(f"{h}  {path}\n", encoding="utf-8")
            check(manifest, [path])
            path.write_bytes(b"different")
            with self.assertRaises(ValueError):
                check(manifest, [path])
        r = example()
        prefix = "key\t" + " ".join(ONE) + "\t"
        out = receive(
            io.StringIO(prefix + "-\n"), r.article, ".", ("keep",), split=True
        )
        self.assertEqual(out, {"keep": None})
        with self.assertRaises(ValueError):
            receive(
                io.StringIO(prefix + "4 4 extra\n"),
                r.article,
                ".",
                ("fake",),
                split=True,
            )
        with self.assertRaises(ValueError):
            receive(
                io.StringIO("wrong_" + prefix + "-\n"),
                r.article,
                ".",
                ("keep",),
                split=True,
            )


@unittest.skipUnless(shutil.which("g++"), "compiled comparisons require g++")
class TestCompiled(unittest.TestCase):
    """Exercise the accelerated ballot on fictitious inputs and unfamiliar words."""

    def test_competitors(self) -> None:
        """Exercise repeated alternatives and ties at multiple competing sites."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            engine = compile_writer(root)
            lefts = (("aa", "a", "r"), ("bb", "b", "s"), ("cc", "b", "r"))
            rights = (("x", "id", "aaa"), ("y", "id", "bbb"), ("x", "part", "ccc"))
            old = ((), ("one",), ("one", "two"), (",",))
            new = ((".",), (".", "xx"), ("x", ".", "then"), (".", "xx", "again"))
            with (
                (root / "train.en.txt").open("w", encoding="utf-8") as a,
                (root / "train.simple.txt").open("w", encoding="utf-8") as b,
            ):
                for n, (lft, rgt, orig, second) in enumerate(
                    product(lefts, rights, old, new)
                ):
                    for _ in range(n % 3 + 1):
                        print(*lft, *orig, *rgt, ".", file=a)
                        print(*lft, *second, *rgt, ".", file=b)
            scan(root, root)
            data = load(root)
            self.assertEqual(len(data.rows), 288)
            (root / "extended.tsv").write_text("", encoding="utf-8")
            inventory = Inventory(root)
            source, raw, answers = (
                root / name for name in ("questions", "raw", "answers")
            )
            inventory.prepare(data, root, root / "inventory")
            for split, words in ((True, old), (False, new)):
                cases = [
                    Query(str(i), (*lft, "one", *rgt, *between, *lft, "one", *rgt))
                    for i, (lft, rgt, between) in enumerate(
                        product(lefts, rights, words)
                    )
                ]
                write_lines(cases, inventory, source)
                subprocess.run(
                    [
                        engine,
                        root / "inventory",
                        "split" if split else "join",
                        source,
                        raw,
                    ],
                    check=True,
                )
                inventory.publish(raw, cases, answers, Writer(data, root, split=split))

    def test_same(self) -> None:
        """Compare all decisions without giving the compiled writer any query names."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            work = Path(temp)
            populate(work)
            scan(work, work)
            learn(work, work)
            data = load(work)
            engine = compile_writer(work)
            inventory = Inventory(work)
            catalog, src, raw, answers = (
                work / k for k in ("catalog", "visible", "raw", "answers")
            )
            inventory.prepare(data, work, catalog)
            for split, text in ((True, ONE), (False, TWO)):
                samples = [
                    Query(f"private id {i}", (w, *text[1:]))
                    for i, w in enumerate(("lorin", "new", "99", "𐐨", "!!", "unknown"))
                ]
                write_lines(samples, inventory, src)
                self.assertNotIn("private", src.read_text(encoding="ascii"))
                subprocess.run(
                    [engine, catalog, "split" if split else "join", src, raw],
                    check=True,
                )
                independent = Writer(data, work, split=split)
                inventory.publish(raw, samples, answers, independent)
                self.assertIn("private", answers.read_text(encoding="utf-8"))
