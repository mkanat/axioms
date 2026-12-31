# ruff: file-ignore[pytest-unittest-assertion]
"""Keep possible and attained answers separate on small explicit sets of pages."""

from __future__ import annotations

import io
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import encode
from ai.training.descriptions.write.run import command
from ai.training.descriptions.write.support.measure import records

if TYPE_CHECKING:
    from ai.training.descriptions.write.support.measure import Case


class TestSupport(unittest.TestCase):
    """Control every available word and position in a handful of descriptions."""

    scorer: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Supply identical prompts with carefully different answers."""
        pairs = [
            ("same long melodic and low notes", "soft warm song"),
            ("same long melodic and low notes", "soft high tone"),
            ("same long melodic and low notes", "clear warm tone"),
            ("different weather tomorrow", "blue red dawn"),
            ("different weather tomorrow", "low blue sky"),
            ("different weather tomorrow", "haze sky"),
            ("singing in concert", "old one two three"),
        ]
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = root / "index"
        idx.mkdir()
        with redirect_stdout(io.StringIO()):
            encode(idx, pairs)
        subprocess.run([command("sites", root), idx], capture_output=True, check=True)
        cls.scorer = cls.enterClassContext(Reader(root, "support"))

    def compare(self, paragraph: str, target: str) -> Case:
        """Ensure every pool is identical in the absence of other evidence."""
        response = self.scorer.ask(paragraph, target)
        self.assertFalse(response.proposals)
        cases = list(records(response.details))
        self.assertEqual(len(cases), 6)
        distinct = {case for _, case in cases}
        self.assertEqual(len(distinct), 1)
        return distinct.pop()

    def test_joint(self) -> None:
        """A new whole can be supplied by a handoff after two agreed words."""
        v = self.compare("same long melodic and low notes", "soft warm tone").result()
        self.assertEqual(v["whole"], 0)
        self.assertEqual(v["elected"], 0)
        self.assertEqual(v["joint_chain"], 1)
        self.assertEqual(v["chain_two"], 0)
        self.assertEqual(v["parallel_new_hit"], 1)
        self.assertEqual(v["reopen"], 0)

    def test_separate(self) -> None:
        """Each direction works independently but the correct length excludes blue."""
        v = self.compare("different weather tomorrow", "blue sky").result()
        self.assertEqual(v["any_mass"], 1)
        self.assertEqual(v["both"], 1)
        self.assertEqual(v["joint"], 0)
        self.assertEqual(v["chain"], 0)

    def test_tie(self) -> None:
        """An observed whole can lose the vote solely through order of witnesses."""
        v = self.compare("different weather tomorrow", "haze sky").result()
        self.assertEqual(v["tied_miss"], 1)
        self.assertEqual(v["whole"], 1)
        self.assertEqual(v["joint_chain"], 1)

    def test_end(self) -> None:
        """All visible Masses agree and only End fails."""
        v = self.compare("singing in concert", "old one two").result()
        self.assertEqual(v["any_mass"], 1)
        self.assertEqual(v["from_start"], 0)
        self.assertEqual(v["from_end"], 0)

    def test_fallback(self) -> None:
        """An unobserved paragraph can receive the right literal answer."""
        v = self.compare("unmatchable", "soft warm song").result()
        self.assertEqual(v["whole"], 0)
        self.assertEqual(v["elected"], 1)
        self.assertEqual(v["fallback_hit"], 1)
