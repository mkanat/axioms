"""Compare marked votes with and without an early spelling constraint."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import contextlib
import io
import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.recurrence.suffix.returns.hide.score import Ballot
from ai.training.recurrence.survey import prepare

ROWS = (
    "oak is near the old town oak district .",
    "ash is near the old town ash district .",
    "fir is near the old town fir district .",
    "elm is by the old town city of elm .",
    "yew is by the old town city of yew .",
    "pine is by the old town city of pine .",
    "palm is by the old town city of palm .",
    "weeping willow is near the old town weeping willow district .",
    "weeping poplar is near the old town weeping poplar district .",
    "weeping birch is near the old town weeping birch district .",
    ". is near the old town . district .",
)


class Contrast(unittest.TestCase):
    """Use the same donor positions before suppressing the earlier anchor."""

    t: ClassVar[Index]
    outputs: ClassVar[list[tuple[Ballot, Ballot]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the shared C positions from hand-written rows."""
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        source = root / "train"
        source.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            build(source, root)
        prepare(root, root)
        cls.t = Index(root)
        sites = cls.t.witnesses(cls.t.encode(["the", "old", "town"]), 3)
        with (root / "toy.positions").open("wb") as raw:
            array("I", sites).tofile(raw)
        with (root / "toy.inputs").open("w", encoding="ascii") as f:
            print(3, len(sites), 3, file=f)
            for w, b in [
                (1, ["is", "near"]),
                (2, ["is", "by"]),
                (1, ["willow", "is", "near"]),
            ]:
                print(len(b), w, *cls.t.encode(b), file=f)
        exe = root / "vote"
        subprocess.run(
            ["g++", "-std=c++20", Path(__file__).with_name("vote.cpp"), "-o", exe],
            check=True,
        )
        subprocess.run([exe, root, root, root / "toy"], check=True)
        cls.outputs = []
        with (root / "toy.tsv").open(encoding="ascii") as rows:
            for line in rows:
                a, b = map(Ballot.parse, line.split("\t"))
                cls.outputs.append((a, b))

    def test_eligible_widths(self) -> None:
        """The three long openings contribute two votes each without B."""
        a, b = self.outputs[0]
        self.assertEqual((a.pages, a.n, a.returned), (6, 6, 6))
        self.assertEqual((b.pages, b.n, b.returned), (10, 13, 13))
        self.assertEqual(a.site, (0, 6, 1, 0))
        self.assertEqual(a.words, b.words)
        self.assertEqual(a.votes, 6)

    def test_changed_vote(self) -> None:
        """Hiding B admits a different complete marked continuation."""
        a, b = self.outputs[1]
        self.assertEqual(a.votes, 4)
        self.assertEqual(a.words[2:4], (-1, -2))
        self.assertEqual(b.votes, 6)
        self.assertEqual(b.words[:2], (-1, -2))
        self.assertEqual(b.apply((777, 888), 2).proposal[:2], (777, 888))

    def test_distance(self) -> None:
        """A third B position excludes short rows even after identity is hidden."""
        a, b = self.outputs[2]
        self.assertEqual((a.pages, a.n, a.selected()), (1, 1, False))
        self.assertEqual((b.pages, b.n, b.selected()), (3, 3, False))
        self.assertEqual(b.tied, 1)
        self.assertEqual(b.site, (7, 7, 1, 0))
