# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Small artificial trials for the independently counted two-sided search."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from functools import cached_property
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.align import ledger, prepare
from ai.training.simple.align.checks.ground import Passage, QueryRows, agreements
from ai.training.simple.align.checks.spelling import SIDES, Source, origins, strings
from ai.training.simple.align.checks.verify import audit, check_seals, record


def fixture(data: Path) -> None:
    """Create ambiguous, missing, reflected, repeated and truncated rows."""
    (data / "different").mkdir()
    common = ["abc abc"] * 63
    en = [
        "lake alpha is a blue lake .",
        "Red blue green .",
        "",
        "2024 IN 2024 .",
        "SHARED 1 Alpha ß lower upper Straße strasse",
        "route north .",
        "rare , pair",
        " ".join(["nod"] * 96 + ["weather"]),
        "tie .",
        "tie .",
        "tie .",
    ]
    simple = [
        "lake alpha is the blue lake .",
        "green Blue red .",
        "",
        "a 2024 example",
        "Shared 1 alpha SS lower upper STRAẞE",
        "route north .",
        "rare pair",
        " ".join(["nod"] * 96),
        "tie .",
        "tie .",
        "tie .",
    ]
    for side, bank in zip(SIDES, (en, simple), strict=True):
        (data / f"train.{side}.txt").write_text(
            "\n".join([*common, *bank]) + "\n", encoding="utf-8"
        )
        (data / "different" / f"train.{side}.txt").write_text(
            "abc abc\nframed [ light ] on a hill\n", encoding="utf-8"
        )
        (data / f"dev.{side}.txt").write_text(
            "abc abc\ntie .\nquiet at the end late\n", encoding="utf-8"
        )
        (data / "different" / f"dev.{side}.txt").write_text(
            "rare tie\n", encoding="utf-8"
        )


class Projection(unittest.TestCase):
    """Check that deleted words retain their coordinates in every view."""

    def test_masks(self) -> None:
        """Suppress recurrences after folding but retain punctuation within a word."""
        row = (
            "STRASSE",
            "an",
            "1",
            "x",
            "straße",
            "strasse",
            "another",
            "green",
            "X",
            "a2",
            "stay-on",
            "!",
            "late",
        )
        self.assertEqual(
            strings(row, hidden=True),
            ("", "", "", "", "", "", "another", "green", "", "", "", "", "late"),
        )
        self.assertEqual(strings(row, hidden=False)[-3:], ("stay-on", "", "late"))

    def test_holes(self) -> None:
        """An omitted position separates otherwise adjacent words."""
        self.assertEqual(
            origins(("one", "", "two", "two")), {("one",), ("two",), ("two", "two")}
        )

    def test_displacements(self) -> None:
        """Each first occurrence contributes once at its original position."""
        x = Passage(("Red", "blue", "green", "blue"), hidden=False)
        y = Passage(("green", "blue", "red"), hidden=False)
        r = agreements(x, y, {("red",): 1})
        self.assertEqual(r[0], (1, 1, 1, 3))
        self.assertEqual(r[9], (1, 1, 3, 3))
        self.assertEqual(r[4], (0,))

    def test_threshold(self) -> None:
        """The 65th paragraph can close a previously open connection."""
        row = ("abc", "abc")
        b = QueryRows([row, ("else",)], hidden=False)
        b.observe("en", 0, row, training=False)
        for i in range(64):
            b.observe("simple", i, row, training=True)
        strength, ids = b.propose(row, "simple")
        self.assertEqual(ids, list(range(64)))
        self.assertEqual(strength, {("abc",): 64, ("abc", "abc"): 64})
        b.observe("simple", 64, row, training=False)
        self.assertEqual(b.propose(row, "simple"), ({}, []))
        self.assertTrue(b.training_ceiling(row, row))
        self.assertEqual(b.available_before(row), 2)
        self.assertFalse(b.available_before(("else",)))


class FullReplay(unittest.TestCase):
    """Independently verify published choices and the limits of the public files."""

    binary: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once, outside any real comparison."""
        cls.binary = prepare.compile_program(
            "match", Path(cls.enterClassContext(TemporaryDirectory()))
        )

    @cached_property
    def data(self) -> Path:
        """Give every perturbation a private corpus."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        fixture(folder)
        return folder

    @property
    def root(self) -> Path:
        """Provide the output staging area for one trial."""
        return self.data / "align"

    def produce(self, part: str, seed: int = 0) -> Path:
        """Publish the actual searches for the small rows."""
        step = prepare.prepare(part, self.data, self.root, seed=seed)
        subprocess.run(
            [self.binary, step / "public", step / "out"],
            capture_output=True,
            check=True,
        )
        ledger.export(part, self.root)
        return step

    def test_admission(self) -> None:
        """A true match disappears at the shared-word ceiling, yet its text is unchanged."""
        self.produce("train")
        self.produce("dev")
        with redirect_stdout(io.StringIO()):
            train = audit("train", self.data)
            dev = audit("dev", self.data)
        for side in SIDES:
            a = train[("visible", side, "same")]
            self.assertEqual(a.omitted_by_pool, 0)
            self.assertGreater(a.primary_ties, 50)
            self.assertGreater(a.abstentions, 0)
            self.assertEqual(dev[("visible", side, "same")].omitted_by_pool, 1)
            v = dev[("visible", side, "same")]
            self.assertEqual(v.training_origins - v.used_origins, 2)
            self.assertEqual(v.rows_with_lost_origin, 1)

    def test_seal(self) -> None:
        """A changed opposition must be detected before opening the keys."""
        step = self.produce("dev")
        path = step / "out" / "visible.en"
        altered = bytearray(path.read_bytes())
        altered[0] ^= 1
        path.write_bytes(altered)
        with self.assertRaisesRegex(ValueError, "Unsealed"):
            check_seals(step)

    def test_mask_corruption(self) -> None:
        """Catch an incorrect unmasking even when the original output is present."""
        step = self.produce("dev")
        file = step / "public" / "simple"
        values = array("I")
        values.frombytes(file.read_bytes())
        values[next(i for i, w in enumerate(values) if w >= 4194304)] ^= 4194304
        file.write_bytes(values.tobytes())
        with (
            self.assertRaisesRegex(ValueError, "Wrong mask"),
            redirect_stdout(io.StringIO()),
        ):
            audit("dev", self.data)

    def test_relabel(self) -> None:
        """Renumber Masses or replace masked symbols without changing their positions."""
        step = self.produce("train")
        changed = self.data / "other"
        saved = self.data / "new"
        changed.mkdir()
        saved.mkdir()
        for mode in ("ids", "masked"):
            for side in SIDES:
                values = array("I")
                values.frombytes((step / "public" / side).read_bytes())
                pos = 0
                while pos < len(values):
                    for j in range(pos + 1, pos + values[pos] + 1):
                        original = values[j]
                        if mode == "ids" and original:
                            values[j] = original ^ 4194303
                        elif mode == "masked" and not original & 4194304:
                            values[j] = 12345
                    pos += values[pos] + 1
                (changed / side).write_bytes(values.tobytes())
            subprocess.run(
                [self.binary, changed, saved], check=True, capture_output=True
            )
            for side in SIDES:
                self.assertEqual(
                    (saved / f"hidden.{side}").read_bytes(),
                    (step / "out" / f"hidden.{side}").read_bytes(),
                )
                same = (saved / f"visible.{side}").read_bytes() == (
                    step / "out" / f"visible.{side}"
                ).read_bytes()
                self.assertEqual(same, mode == "ids")

    def summary(self, seed: int) -> list[tuple[int, int, int]]:
        """Return ranks and choices in the original physical order of a set of rows."""
        step = self.produce("train", seed=seed)
        en = Source(self.data, "train", "en", seed=seed)
        simple = Source(self.data, "train", "simple", seed=seed)
        out = []
        with redirect_stdout(io.StringIO()):
            audit("train", self.data, seed=seed)
        with (step / "out" / "visible.en").open("rb") as file:
            for i in en.index:
                rank, row, ties = record(file, i)[:3]
                out.append((rank, ties, simple.order[row] if ties else -1))
        return out

    def test_permutations(self) -> None:
        """A new physical ordering changes some tied choices and no unique winners."""
        a = self.summary(0)
        b = self.summary(1)
        self.assertNotEqual(a, b)
        for x, y in zip(a, b, strict=True):
            self.assertEqual(x[:2], y[:2])
            if x[1] <= 1:
                self.assertEqual(x, y)
