# ruff: file-ignore[pytest-unittest-assertion]
"""Construct a genuinely two-source answer and test single-source alternatives."""

from __future__ import annotations

import io
import subprocess
import unittest
from contextlib import redirect_stdout
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.combine.certify import Evidence, Proof, admits
from ai.training.descriptions.write.combine.ledger import decode
from ai.training.descriptions.write.encode import encode
from ai.training.descriptions.write.run import command
from ai.training.descriptions.write.score import Answer
from ai.training.descriptions.write.verify.positions import Boundaries, transplant

if TYPE_CHECKING:
    from ai.training.descriptions.write.combine.ledger import TrialRow
    from ai.training.descriptions.write.verify.positions import Move


def compatible(steps: tuple[Move, ...]) -> bool:
    """Inspect every pair directly in all three coordinate systems."""
    for a, b in combinations(steps, 2):
        if (
            set(range(a.d, a.d + a.v)) & set(range(b.d, b.d + b.v))
            or set(range(a.y, a.y + a.v)) & set(range(b.y, b.y + b.v))
            or set(range(a.x, a.x + a.w)) & set(range(b.x, b.x + b.w))
        ):
            return False
    return True


class TestProof(unittest.TestCase):
    """The proof works from End and can be checked against all subsets."""

    def test_exhaustive(self) -> None:
        """Enumerate every nonoverlapping choice, including omitted earlier moves."""
        for prompt, old, name in (
            ((1, 5, 2, 6, 4, 3), (1, 7, 9, 2, 8, 3), (7, 9, 11, 8)),
            ((1, 5, 2), (1, 7, 2), (7, 11, 7)),
            ((1, 3, 2, 4, 3, 5), (1, 7, 2, 4, 8, 5), (7, 11, 8)),
        ):
            options = list(Boundaries(prompt).intervals(old, name))
            self.assertGreaterEqual(len(options), 2)
            answers = {
                transplant(prompt, name, sorted(group, key=lambda m: m.d))
                for k in range(len(options) + 1)
                for group in combinations(options, k)
                if compatible(group)
            }
            words = {w for answer in answers for w in answer}
            for n in range(5):
                for candidate in product(words, repeat=n):
                    self.assertEqual(
                        admits(prompt, name, options, candidate), candidate in answers
                    )
            for result in answers:
                self.assertTrue(admits(prompt, name, options, result))

    def test_duplicate(self) -> None:
        """Two short positions cannot use the same visible or prior interval twice."""
        prompt = (1, 5, 2)
        old = (1, 7, 2)
        name = (7, 11, 7)
        options = list(Boundaries(prompt).intervals(old, name))
        self.assertFalse(admits(prompt, name, options, (5, 11, 5)))
        self.assertTrue(admits(prompt, name, options, (7, 11, 5)))
        self.assertTrue(admits(prompt, name, options, (5, 11, 7)))


class TestAssembly(unittest.TestCase):
    """Each structured prompt shares runs with its own group of short rows."""

    reader: ClassVar[Reader]
    data: ClassVar[Evidence]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Prepare changed-width, omitted-move and one-repair examples."""
        pairs = [
            ("Moon prizes for Sora come first .", "Sora near Dune"),
            ("Sea rewards for Isel happen again .", "Calet near Isel"),
            ("song rises over Brook quietly", "Brook near Castle"),
            ("Rain settles over Grove gently", "Dune near Grove"),
            (
                "Rain settles over Grove gently start in a near phrase end",
                "West near Grove",
            ),
            (
                "songs echo across the valley before Sora near Dune now",
                "Sora near Dune",
            ),
            ("Calet sends a boat for Isle beyond dusk .", "Calet near Isle"),
        ]
        base = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = base / "index"
        idx.mkdir()
        with redirect_stdout(io.StringIO()):
            encode(idx, pairs)
        subprocess.run([command("sites", base), idx], capture_output=True, check=True)
        cls.reader = cls.enterClassContext(Reader(base, "combine"))
        cls.data = Evidence(idx)

    def ask(self, prompt: str) -> TrialRow:
        """Decode the same reply and position format as the full study."""
        reply = self.reader.ask(prompt)
        values = {
            k: Answer(a.state, tuple(a.words.split()))
            for k, a in reply.proposals.items()
        }
        return decode(0, prompt, values, reply.details)

    def test_exclusive(self) -> None:
        """Neither donor mentions the missing half in its original paragraph."""
        p = "Moon prizes for East Vale come first . Sea rewards for West Fell happen again ."
        row = self.ask(p)
        self.assertEqual(row.counts.retained, 2)
        self.assertEqual(row.counts.checked, 1)
        for suffix, words in (
            ("", "east vale near west fell"),
            ("_neither", "sora near isel"),
            ("_first", "east vale near isel"),
            ("_last", "sora near west fell"),
            ("_swapped", "west fell near east vale"),
            ("_left", "east vale near dune"),
            ("_right", "calet near west fell"),
        ):
            self.assertEqual(
                row.replies["exclusive" + suffix].words, tuple(words.split())
            )
        self.assertFalse(Proof(self.data, row, (0, 1)).check())

    def test_crossed(self) -> None:
        """The answer order can be the reverse of the order in the supplied text."""
        p = "Sea rewards for West Fell happen again . Moon prizes for East Vale come first ."
        row = self.ask(p)
        placements = row.pairs["exclusive"]
        self.assertGreater(placements.x, placements.z)
        self.assertEqual(
            row.replies["exclusive"].words, ("east", "vale", "near", "west", "fell")
        )
        self.assertFalse(Proof(self.data, row, (0, 1)).check())

    def test_alternative(self) -> None:
        """A third source could have supplied the answer by omitting its first move."""
        p = "song rises over West quietly Rain settles over East gently start in a new phrase end"
        row = self.ask(p)
        self.assertEqual(row.replies["formed"].words, ("west", "near", "east"))
        self.assertFalse(row.active("exclusive"))
        self.assertTrue(Proof(self.data, row, (2, 3, 4)).check())

    def test_repair(self) -> None:
        """The omitted reference in the elected row can be supplied from another."""
        p = "songs echo across the valley before Green near valley side . She sends a boat for Coast beyond dusk ."
        row = self.ask(p)
        self.assertEqual(row.replies["selected"].words, ("green", "near", "dune"))
        self.assertEqual(row.replies["repair"].words, ("green", "near", "coast"))
        self.assertNotEqual(row.replies["repair"], row.replies["repair_shift"])
        Proof(self.data, row, (5, 6)).repair()

    def test_abstain(self) -> None:
        """A single supporter cannot be a second contributor to the same answer."""
        row = self.ask("Moon prizes for East Vale come first .")
        self.assertFalse(row.active("joined"))
        self.assertFalse(row.active("repair"))
        self.assertFalse(self.ask("entirely novel").active("exclusive"))
