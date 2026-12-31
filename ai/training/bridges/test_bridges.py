"""Check disjoint selection, blind tasks, population denominators and both scans."""

# ruff: file-ignore[pytest-unittest-assertion]  # Keep the suite dependency-free.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ai.training.bridges.compare import best, credit, partner
from ai.training.bridges.frames import Frame, all_frames
from ai.training.bridges.independent import extract
from ai.training.bridges.meaning import level
from ai.training.bridges.propose import Profile, apart, letters, transfer
from ai.training.bridges.readings import Display, panels
from ai.training.bridges.sets import EDGES, Evidence, Words, choose, separate
from ai.training.bridges.tables import Cells, Observation, numbers
from ai.training.completion.index import Index, build

GROUP = Words(("ask", "give", "lend", "tell"), 2, 0, 2, Fraction(1, 3))


class ChoiceTest(unittest.TestCase):
    """Check the source of every vote and the case of no unique assignment."""

    def test_frames(self) -> None:
        """Deduplicate repeated uses and distinguish changes of length and sign."""
        rows = [
            "I can sing well .",
            "I can run well .",
            "I can run well .",
            "I can not run well .",
            "I sing well .",
            "I run well .",
        ]
        self.assertEqual(list(all_frames(rows)), [Frame(2, 0, ("run", "sing"))])
        self.assertEqual(extract(rows[0], rows[1]), ("run", "sing"))
        self.assertIsNone(extract(rows[0], rows[3]))

    def test_pairing(self) -> None:
        """Every word must have every other possible partner exactly once."""
        for i in range(4):
            adjacent = {partner(h, i) for h in range(3)}
            self.assertEqual(adjacent, set(range(4)) - {i})
            for h in range(3):
                self.assertEqual(partner(h, partner(h, i)), i)
        tie = {e: Fraction(1) for e in EDGES}
        self.assertEqual(best(tie), (0, 1, 2))
        self.assertEqual(credit(best(tie), [1, 0, 0]), Fraction(1, 3))
        tie[(0, 1)] = Fraction()
        self.assertEqual(best(tie), (1, 2))

    def test_select(self) -> None:
        """Avoid letting one huge pair outweigh the second link."""
        x, y, z, w = GROUP.words
        e = Evidence(dict.fromkeys(GROUP.words, 20), set(GROUP.words), Counter())
        self.assertEqual(choose(GROUP.words, e), (-1, 0))
        e.narrow[(x, y)] = 19
        e.narrow[(x, w)] = 3
        e.narrow[(y, z)] = 10
        self.assertEqual(choose(GROUP.words, e), (2, Fraction(3, 37)))
        other = GROUP._replace(words=("act", "cry", "jump", "run"))
        third = GROUP._replace(words=("ask", "cry", "jump", "run"))
        self.assertEqual(list(separate([GROUP, third, other])), [GROUP, other])

    def test_transfer(self) -> None:
        """Exclude already observed placements, single-book and shared evidence."""
        a = Profile(
            [1] * 4,
            {1: [{"once": Observation(1, 1, 1)}, {}, {}, {}], -1: [{}, {}, {}, {}]},
        )
        r = Observation(2, 2, 1)
        adj = {
            "new": r,
            "both": r,
            "once": r,
            "book": Observation(10, 1, 3),
            "next": Observation(4, 2, 4),
            "lend": r,
            ".": r,
        }
        b = Profile(
            [1] * 4, {1: [adj, {}, {"both": r}, {}], -1: [{}, {"once": r}, {}, {}]}
        )
        got = [(o.word, o.sign, o.rank) for o in transfer(0, GROUP, a, b)]
        self.assertEqual(got, [("once", -1, 1), ("new", 1, 1), ("next", 1, 2)])

    def test_forms(self) -> None:
        """Apply the spelling screen to all six edges."""
        self.assertEqual(letters("note", "tone"), 2)
        self.assertTrue(apart(GROUP))
        self.assertFalse(apart(GROUP._replace(words=("saw", "sit", "sing", "sat"))))

    def test_readers(self) -> None:
        """Mask other variants, reverse order and require both readers."""
        cases = [Display(1, e, f"alpha{i}", f"beta{i}") for i, e in enumerate(EDGES)]
        p = panels(cases, "a", "test", 1)
        self.assertEqual([len(v) for v in p.values()], [1] * 6)
        for item in cases:
            _, x, y = item.text("a").split("\t")
            self.assertEqual(item.text("b").split("\t")[1:], [y, x])
        self.assertEqual(
            [level(x) for x in [("S", "S"), ("S", "C"), ("C", "O"), ("U", "X")]],
            [3, 2, 1, 0],
        )


def compile_cpp(stem: str, path: Path) -> Path:
    """Compile only the small position counters inside the temporary directory."""
    exe = path / stem
    subprocess.run(
        ["g++", "-std=c++17", Path(__file__).with_name(stem + ".cpp"), "-o", exe],
        check=True,
    )
    return exe


@unittest.skipUnless(shutil.which("g++"), "C++17 compiler unavailable")
class CountingTest(unittest.TestCase):
    """Verify the document limits and signs of both independent counters."""

    def test_book_limits(self) -> None:
        """Never cross paragraph or document boundaries or read a withheld book."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            lines = path / "rows"
            lines.write_text("x y x y\ny x\nx y\nx z\n", encoding="utf-8")
            build(lines, path)
            t = Index(path)
            x, y, z = t.encode(["x", "y", "z"])
            numbers(path / "books", [t.starts[i] for i in (0, 2, 3)])
            numbers(path / "focus", [x])
            exe = compile_cpp("neighbors", path)
            subprocess.run(
                [
                    exe,
                    path / "text",
                    path / "focus",
                    path / "books",
                    path / "demo.cells",
                ],
                check=True,
            )
            c = Cells(path, "demo", t)
            self.assertEqual(c.totals["x"], 4)
            self.assertEqual(c.side("x", 1)["y"], Observation(3, 2, 2))
            self.assertEqual(c.side("x", -1)["y"], Observation(2, 1, 4))
            self.assertNotIn("z", c.side("x", 1))
            probe = compile_cpp("probe", path)
            query = path / "questions"
            query.write_text(f"{x} {y}\n{x} {z}\n", encoding="utf-8")
            results = path / "result"
            subprocess.run(
                [probe, path / "text", path / "books", query, "3", results], check=True
            )
            seen = [
                list(map(int, row.split()))
                for row in results.read_text(encoding="utf-8").splitlines()
            ]
            self.assertIn([x, y, 1, 3, 0, 1, 2, 2, t.starts[2]], seen)
            self.assertIn([x, y, -1, 2, 0, 0, 1, 4, 0], seen)
            numbers(path / "books", [t.starts[i] for i in (3, 4)])
            subprocess.run(
                [probe, path / "text", path / "books", query, "1", results], check=True
            )
            final = results.read_text(encoding="utf-8")
            self.assertIn(f"{x}\t{z}\t1\t1\t0\t0\t1\t{t.starts[3]}\t0\n", final)
