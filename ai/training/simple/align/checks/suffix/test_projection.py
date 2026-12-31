# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Plant changes of incidence, coverage and recognition caused by masking."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.align import ledger, prepare, score
from ai.training.simple.align.checks.spelling import SIDES
from ai.training.simple.align.checks.suffix.assess import assess
from ai.training.simple.align.checks.suffix.project import WORD, predict, project
from ai.training.simple.align.checks.test_ground import fixture
from ai.training.simple.align.checks.verify import MASKS


class Spelling(unittest.TestCase):
    """Check what enters both projected observations."""

    def test_exact_words(self) -> None:
        """Do not shorten the text or bridge punctuation."""
        words = [
            "Title",
            "at",
            "position",
            "one",
            "title",
            "simple",
            ".",
            "Foo",
            "1",
            "abc123",
            "rôle",
            "ß",
        ]
        codes = {}
        old = tuple(prepare.row(" ".join(words).encode(), codes)[1:])
        values, counts = project(tuple(words), old)
        names = {v: k for k, v in codes.items()} | {0: ""}
        visible = [names[v & WORD] for v in values]
        lower = [names[v & WORD] if v & prepare.HIDDEN else "" for v in values]
        self.assertEqual(counts, (4, 3, 1))
        self.assertEqual(
            visible,
            [""] * 4 + ["title", "simple", "", "foo", "1", "abc123", "rôle", "ss"],
        )
        self.assertEqual(
            lower, [""] * 4 + ["title", "simple", "", "", "", "", "rôle", "ss"]
        )
        self.assertEqual(old[7:10], tuple(values[7:10]))

    def test_broken_mask(self) -> None:
        """A changed original mask is an error even if masking would hide it."""
        with self.assertRaisesRegex(ValueError, "Unexpected original mask"):
            project(("title",), (1 | prepare.HIDDEN,))


class MaskChanges(unittest.TestCase):
    """Compare direct and projected choices made by the same executable."""

    program: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the original search once for all trial inputs."""
        cls.program = prepare.compile_program(
            "match", Path(cls.enterClassContext(TemporaryDirectory()))
        )

    def publish(self, data: Path) -> Path:
        """Publish original and revised decisions independently."""
        base = data / "align"
        prepare.write(prepare.prepare("dev", data, base), self.program)
        ledger.export("dev", base)
        return predict("dev", data, binary=self.program)

    def test_interventions(self) -> None:
        """The compared texts can keep every word yet gain a route and win."""
        data = Path(self.enterContext(TemporaryDirectory()))
        fixture(data)
        for side, opening in (("en", "west"), ("simple", "north")):
            (data / f"dev.{side}.txt").write_text(
                "! ? . , abc\nEcho is also here echo\n2019 odd head now Row2\n"
                f"{opening} X X X west\n",
                encoding="utf-8",
            )
        alt = self.publish(data)
        self.assertFalse((alt / "key").exists())
        score.run("dev", data, data / "align")
        effects = assess("dev", data)
        for side in SIDES:
            shift = effects[("visible_to_suffix", "same", side, "places", "neither")]
            self.assertEqual((shift.n, shift.gains, shift.routes_opened), (1, 1, 1))
            restricted = effects[("suffix_to_lower", "same", side, "places", "all")]
            self.assertEqual((restricted.losses, restricted.routes_closed), (1, 1))
            repeated = effects[("lower_to_hidden", "same", side, "places", "both")]
            self.assertEqual((repeated.losses, repeated.routes_closed), (1, 1))
            changed = "question" if side == "en" else "counterpart"
            self.assertEqual(
                effects[("lower_to_hidden", "same", side, "places", changed)].losses,
                1,
            )
        for name in ("layers.tsv", "effects.tsv"):
            self.assertTrue((alt / name).is_file())

    def test_no_change(self) -> None:
        """Unchanged projections must have bitwise identical decisions and observations."""
        data = Path(self.enterContext(TemporaryDirectory()))
        fixture(data)
        for path in data.rglob("*.txt"):
            path.write_text(
                "! ! ! ! lower word\n! ! ! ! other word\n", encoding="utf-8"
            )
        alt = self.publish(data)
        base = data / "align" / "dev"
        for side in SIDES:
            for path in (f"public/{side}", *(f"out/{mask}.{side}" for mask in MASKS)):
                self.assertEqual((base / path).read_bytes(), (alt / path).read_bytes())

    def test_seal(self) -> None:
        """A change to the private counts is detected before any labels are read."""
        data = Path(self.enterContext(TemporaryDirectory()))
        fixture(data)
        alt = self.publish(data)
        counts = alt / "changes" / "en"
        counts.write_bytes(counts.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "Altered observations"):
            assess("dev", data)
        self.assertFalse((alt / "key").exists())
