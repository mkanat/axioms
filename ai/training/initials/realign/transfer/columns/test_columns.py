"""Check the original literal cutoffs, joint positions and disjoint evidence."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.initials.inventory import following, project
from ai.training.initials.realign.transfer.columns.prepare import HERE
from ai.training.initials.realign.transfer.columns.write import Columns, Response
from ai.training.initials.write import Choice

PREFIX = ("Alpha", "Beta", "XX")


def archive(support: int) -> Columns:
    """Set a larger pair margin than first-token margin at the final spelling."""
    c = Columns(set())
    c.add("1XX", Choice(10, 4, "one"), Choice(10, 3, "two words"))
    shape = "_____UUU"
    c.add("R" + shape, Choice(10, 2, "ABC"), Choice(10, 2, "ABC )"))
    c.lookup.tables[("one", "mask")]["XX"] = Choice(4, 1, "11")
    c.lookup.tables[("revised", "mask")][shape] = Choice(6, support, "111")
    c.lookup.tables[("revised", "rules")][shape] = Choice(10, support, "111")
    return c


def scan(fixture: Path, windows: str) -> tuple[list[str], list[str]]:
    """Run the actual observation producer on two small article groups."""
    exe = fixture / "emit"
    subprocess.run(
        ["g++", "-std=c++20", Path(__file__).with_name("emit.cpp"), "-o", exe],
        check=True,
    )
    edges = fixture / "ends"
    left = fixture / "01"
    right = fixture / "23"
    prompts = fixture / "prompts"
    edges.write_text("2\t1\n8\t2\n", encoding="ascii")
    left.write_text("AA\n", encoding="ascii")
    right.write_text("of\n.\n", encoding="ascii")
    r = subprocess.run(
        [exe, edges, left, right, prompts],
        input=windows,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    return r.stdout.splitlines(), prompts.read_text(encoding="utf-8").splitlines()


class TestColumns(unittest.TestCase):
    """Probe the choices separately from the observed source text."""

    def test_unseen(self) -> None:
        """Return an empty choice if the longest repeated suffix and shape fail."""
        c = Columns(set())
        self.assertEqual(c.answer(PREFIX), Response("", "", "", "", 0))
        c.add("1XX", Choice(1, 1, "once"), Choice(1, 1, "once only"))
        c.add("R_____UUU", Choice(1, 1, "shape"), Choice(1, 1, "shape wins"))
        self.assertEqual(
            c.answer(PREFIX), Response("shape", "shape wins", "shape", "shape wins", 1)
        )

    def test_tied(self) -> None:
        """Use a column of two observations even with a single winning witness."""
        c = Columns(set())
        c.add("1XX", Choice(6, 3, "one"), Choice(6, 3, "one all"))
        c.add("2Beta XX", Choice(2, 1, "two"), Choice(2, 1, "two all"))
        c.add("3Alpha Beta XX", Choice(1, 1, "once"), Choice(1, 1, "once all"))
        self.assertEqual(
            c.answer(PREFIX), Response("two", "two all", "two", "two all", 6)
        )

    def test_switches(self) -> None:
        """Require both a strict advantage overall and support at the last word."""
        self.assertEqual(
            archive(5).answer(PREFIX), Response("one", "two words", "one", "ABX )", 10)
        )
        self.assertEqual(
            archive(3).answer(PREFIX),
            Response("one", "two words", "one", "two words", 10),
        )

    def test_windows(self) -> None:
        """Check both directions, shorter prefixes, End and an empty prefix."""
        records = [
            ("AA", ""),
            ("of AA", "one"),
            ("of AA", "two words"),
            ("the quick brown fox jumped over A B C . BC", "the rest"),
            ("", "x"),
            ("aB", "y"),
            ("AÈ", "z"),
            ("XX2", "four"),
        ]
        windows = ""
        expected = []
        prompts = []
        for i, (p, tail) in enumerate(records):
            words = tuple(p.split())
            n = len(words)
            windows += f"{i}\t{n}\t{p}\t{tail}\n"
            shape = project(words, {"AA"} if i < 2 else {"of", "."})
            side = 1 if i < 2 else 2
            source = "23" if i < 2 else "01"
            first, *second = following(tuple(tail.split()), 2).split()
            keys = ["R" + shape.revised]
            if i < 4:
                keys.extend(("1" + shape.one, "2" + shape.two, "3" + shape.three))
                prompts.append(f"{i}\t{n}\t{source}\t{p}")
            for k in keys:
                expected.append(f"{k}\t{first}\t{' '.join(second)}\t{side}")
        HERE.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=HERE) as tmp:
            emitted, observed = scan(Path(tmp), windows)
        self.assertEqual(expected, emitted)
        self.assertEqual(prompts, observed)


if __name__ == "__main__":
    unittest.main()
