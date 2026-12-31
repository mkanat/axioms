# ruff: file-ignore[pytest-unittest-assertion]
"""Reflect small candidate sets and compare full and one-position decisions."""

from __future__ import annotations

import io
import subprocess
import unittest
from collections import Counter
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.direction.run import events
from ai.training.descriptions.write.encode import encode
from ai.training.descriptions.write.run import command


def flip(name: str) -> str:
    """Move every left decision to the right and every right decision to the left."""
    which = {"left": "right", "right": "left"}
    return "_".join(which.get(k, k) for k in name.split("_"))


def independent(names: tuple[str, ...]) -> str:
    """Supply one elected column back to the independent writer at each call."""
    prefix: list[str] = []
    while True:
        k = len(prefix)
        rows = [s.split() for s in names if s.split()[:k] == prefix]
        n = Counter(map(len, rows)).most_common(1)[0][0]
        if n == k:
            return " ".join(prefix)
        columns = [
            Counter(col).most_common(1)[0][0]
            for col in zip(*(s for s in rows if len(s) == n), strict=True)
        ]
        prefix.append(columns[k])


class TestDirection(unittest.TestCase):
    """Each prompt finds the same supporters in ordinary and in reversed form."""

    reader: ClassVar[Reader]
    cases: ClassVar[list[tuple[str, ...]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Try all triples of one- and two-word answers from a two-Mass vocabulary."""
        words = ("on", "go", "go on", "on go", "on on", "go go")
        cls.cases = [
            ("stone road", "stone sea", "small sea"),
            ("first way", "other way", "high road", "first", "first"),
            ("soft warm song", "soft high tone", "clear warm tone", "new warm tone"),
            *product(words, repeat=3),
        ]
        observations = []
        for i, group in enumerate(cls.cases):
            for name in group:
                observations.extend(
                    (
                        (f"before{i}", name),
                        (f"mirror{i}", " ".join(reversed(name.split()))),
                    )
                )
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = root / "index"
        idx.mkdir()
        with redirect_stdout(io.StringIO()):
            encode(idx, observations)
        subprocess.run([command("sites", root), idx], capture_output=True, check=True)
        cls.reader = cls.enterClassContext(Reader(root, "direction"))

    def test_side(self) -> None:
        """Holding all votes fixed, first and last majorities can disagree."""
        answers = self.reader.ask("before0").proposals
        self.assertEqual(answers["left"].words, "stone road")
        self.assertEqual(answers["right"].words, "stone sea")

    def test_revision(self) -> None:
        """One new leading word can change the preferred distance to End."""
        result = self.reader.ask("before1")
        self.assertEqual(result.proposals["fixed_left"].words, "first way")
        self.assertEqual(result.proposals["replan_left"].words, "first")
        self.assertEqual(events(list(result.details))["replan_left"].revisions, 1)

    def test_novel(self) -> None:
        """Allow an answer under joint columns that no whole supporter supplied."""
        result = self.reader.ask("before2")
        found = events(list(result.details))
        for rule in ("parallel", "open_left", "fixed_open_left"):
            self.assertEqual(result.proposals[rule].words, "soft warm tone")
            self.assertEqual(found[rule].new, 1)
        self.assertEqual(result.proposals["replan_left"].words, "soft warm song")

    def test_symmetry(self) -> None:
        """Every rule has a corresponding decision on the reflected evidence."""
        for i, group in enumerate(self.cases):
            a = self.reader.ask(f"before{i}")
            b = self.reader.ask(f"mirror{i}")
            x = events(list(a.details))
            y = events(list(b.details))
            self.assertEqual(a.proposals["replan_left"].words, independent(group))
            for rule, answer in a.proposals.items():
                reflected = b.proposals[flip(rule)]
                self.assertEqual(answer.state, "end")
                self.assertEqual(reflected.state, "end")
                self.assertEqual(answer.words.split(), reflected.words.split()[::-1])
                self.assertEqual(x[rule], y[flip(rule)])
                self.assertEqual(x[rule].pages, len(group))
                self.assertEqual(x[rule].new, int(answer.words not in group))
                if not rule.startswith("parallel") and "open" not in rule:
                    self.assertIn(answer.words, group)
