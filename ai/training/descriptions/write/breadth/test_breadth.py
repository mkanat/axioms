# ruff: file-ignore[pytest-unittest-assertion]
"""Check the distinction between exact rows, column agreement and changed openings."""

from __future__ import annotations

import io
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import encode
from ai.training.descriptions.write.run import command


class TestBreadth(unittest.TestCase):
    """Use disjoint inventories to give each group a predictable range of sites."""

    writer: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Include three descriptions whose common columns form a fourth."""
        pairs = [
            ("same long melodic and low notes", "soft warm song"),
            ("same long melodic and low notes", "soft high tone"),
            ("same long melodic and low notes", "clear warm tone"),
            ("five birds from Cala nest near here", "birds from Cala"),
            ("silent over sea then entered Erie", "trip to Erie via land"),
            ("purely unknown training data about cars", "cars"),
            ("purely unknown training data about planes", "travel"),
            ("purely unknown training data about trucks", "trucks"),
            ("reliable yet dry in moist areas before night", "moist areas"),
        ]
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = root / "index"
        idx.mkdir()
        with redirect_stdout(io.StringIO()):
            encode(idx, pairs)
        subprocess.run([command("sites", root), idx], capture_output=True, check=True)
        cls.writer = cls.enterClassContext(Reader(root, "breadth"))

    def test_new(self) -> None:
        """No donor supplied all three winning columns at once."""
        a = self.writer.ask("same long melodic and low notes").proposals
        self.assertEqual(a["parallel"].words, "soft warm tone")
        self.assertEqual(a["parallel_raw"].words, "soft warm tone")
        self.assertEqual(a["serial"].words, "soft warm song")
        self.assertEqual(a["broad"].words, "soft warm song")
        self.assertNotEqual(a["parallel"].donor, a["serial"].donor)

    def test_blank(self) -> None:
        """An unseen interval can occur in a noncontiguous description."""
        old = self.writer.ask("five birds from West Darn nest near here")
        answer = old.proposals
        self.assertEqual(answer["broad"].words, "birds from west darn")
        self.assertEqual(answer["original"].words, "birds from cala")
        self.assertEqual(answer["linked"], answer["broad"])
        self.assertEqual(answer["original"].donor, answer["broad"].donor)
        self.assertEqual(old.details, (1, 1, 1))

    def test_conditional(self) -> None:
        """No implied origin breaks for travel, though the other proposals have one."""
        a = self.writer.ask("purely unknown training data about").proposals
        self.assertEqual(a["unaltered"].words, "cars")
        self.assertEqual(a["linked_raw"].words, "travel")

    def test_close(self) -> None:
        """An unknown last Mass can provoke a pass or an explicit immediate End."""
        r = self.writer.ask("never matched", "arbitrarily").proposals
        self.assertEqual(r["tail"].state, "pass")
        self.assertEqual(r["close"].state, "end")
        self.assertEqual(r["close"].words, "")

    def test_edge(self) -> None:
        """An unmatched paragraph flank leaves the visible opening to supply a move."""
        p = "silent over sea then sailed from Alfheim west"
        r = self.writer.ask(p, "trip to Alfheim")
        self.assertEqual(r.details, (1, 0, 0, 1, 0, 0, 1))
        self.assertEqual(r.proposals["edge"].words, "via land")
        self.assertEqual(r.proposals["tail"].state, "pass")
        self.assertEqual(r.proposals["both"], r.proposals["edge"])
        self.assertEqual(self.writer.ask(p, "ship via").proposals["tail"].words, "land")
        self.assertEqual(r, self.writer.ask(p, "trip to Alfheim"))

    def test_weak(self) -> None:
        """A single agreement on each side is sufficient only for the weak rule."""
        p = "reliable yet dry as in snowy areas where night"
        v = self.writer.ask(p).proposals
        self.assertEqual(v["three"].words, "moist areas")
        self.assertEqual(v["broad"].words, "snowy areas")
        self.assertEqual(v["wider"], v["three"])
