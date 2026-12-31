# ruff: file-ignore[pytest-unittest-assertion]
"""Create a chain in which each exchange discloses another position."""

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


class TestAgain(unittest.TestCase):
    """Distinct fixtures prevent the desired outcomes from sharing votes."""

    writer: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the two training rows using invented examples only."""
        pairs = [
            (
                "A bright line ran through Sora and Calet before dawn .",
                "Calet via Sora",
            ),
            (
                "The morning boat went from Cale to Jean then Oru by day .",
                "Oru via Jean from Cale",
            ),
            ("Eight ships moved out past Borka near Shale at dusk .", "Shale port"),
        ]
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = root / "index"
        idx.mkdir()
        with redirect_stdout(io.StringIO()):
            encode(idx, pairs)
        subprocess.run([command("sites", root), idx], capture_output=True, check=True)
        cls.writer = cls.enterClassContext(Reader(root, "again"))

    def test_second(self) -> None:
        """Two-sided agreement alone admits a slot with a movable position to its left."""
        row = self.writer.ask(
            "A bright line ran through East Vale and Isla before noon ."
        )
        a = row.proposals
        self.assertEqual(a["initial"].words, "calet via east vale")
        self.assertEqual(a["repeat"].words, "isla via east vale")
        self.assertEqual(a["independent"], a["repeat"])
        self.assertEqual(a["displace"], a["initial"])
        self.assertEqual(a["second"], a["repeat"])
        self.assertEqual(row.details[5], 1)

    def test_three(self) -> None:
        """Alignments stretch differently when the row order is reversed."""
        row = self.writer.ask(
            "The morning boat went from Bay Town to Isle then Utopia by night ."
        )
        a = row.proposals
        self.assertEqual(a["initial"].words, "oru via jean from bay town")
        self.assertEqual(a["second"].words, "oru via isle from bay town")
        self.assertEqual(a["repeat"].words, "utopia via isle from bay town")
        self.assertEqual(row.details[5], 2)
        self.assertEqual(row.details[3], 1)

    def test_unmentioned(self) -> None:
        """A changed place not mentioned in the shorter row can help realignment."""
        row = self.writer.ask(
            "Eight ships moved out past Durn near Porto at the start of the day ."
        )
        a = row.proposals
        self.assertEqual(a["initial"].words, "shale port")
        self.assertEqual(a["repeat"], a["initial"])
        self.assertEqual(a["helper"].words, "porto port")
        self.assertEqual(row.details[4], 1)

    def test_covering(self) -> None:
        """A longer replacement winning by End can hide the useful smaller one."""
        row = self.writer.ask("Eight ships moved out past Durn near Porto at night .")
        self.assertEqual(row.proposals["helper"].words, "shale port")

    def test_identical(self) -> None:
        """No movement even across repeated invocations on an unchanged paragraph."""
        text = "A bright line ran through Sora and Calet before dawn ."
        one = self.writer.ask(text)
        self.assertEqual(one, self.writer.ask(text))
        self.assertEqual(one.details[1:5], (0, 0, 0, 0))
        self.assertEqual(one.proposals["repeat"].words, "calet via sora")
