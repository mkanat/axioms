# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the independence of reverse links and exact handling of exported rows."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from functools import cached_property
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.align import ledger, prepare
from ai.training.simple.align.checks.reverse import audit_returns
from ai.training.simple.align.checks.test_ground import fixture


class FollowChoices(unittest.TestCase):
    """Plant reciprocal errors and a reciprocal destination in the other cohort."""

    program: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once for all the small checks."""
        cls.program = prepare.compile_program(
            "match", Path(cls.enterClassContext(TemporaryDirectory()))
        )

    @cached_property
    def data(self) -> Path:
        """Prepare separate inputs and exports for each perturbation."""
        data = Path(self.enterContext(TemporaryDirectory()))
        fixture(data)
        first = "wide road on this hill evergreen"
        second = "city park by this river elm"
        additions = [
            ("en", first, second, "onlyone", "removed"),
            ("simple", second, first, "onlyone", "unseen"),
        ]
        for side, *rows in additions:
            with (data / f"train.{side}.txt").open("a", encoding="utf-8") as f:
                print(*rows, sep="\n", file=f)
        for side, value in (("en", "unseen"), ("simple", "removed")):
            path = data / "different" / f"train.{side}.txt"
            with path.open("a", encoding="utf-8") as f:
                print(value, file=f)
        root = data / "align"
        prepare.write(prepare.prepare("train", data, root), self.program)
        ledger.export("train", root)
        return data

    @property
    def root(self) -> Path:
        """The staged public choices of this test case."""
        return self.data / "align"

    def test_returns(self) -> None:
        """A correct reverse selection can contradict the supplied pairing."""
        with redirect_stdout(io.StringIO()):
            outcomes, exports = audit_returns("train", self.data)
        visible = outcomes["visible"]
        self.assertGreaterEqual(visible.strict - visible.strict_correct, 4)
        self.assertGreater(visible.mutual, visible.strict)
        self.assertEqual(visible.replayed, visible.primary_questions)
        self.assertEqual(visible.bag_questions, 0)
        self.assertEqual(outcomes["hidden"].bag_questions, visible.replayed // 2)
        self.assertGreater(exports["train.pairs.tsv"].removed, 0)
        for group in exports.values():
            self.assertEqual(
                group.rows, group.abstentions + group.removed + group.issued
            )

    def test_additional_questions(self) -> None:
        """A smaller sample must still include the exact opposite destinations."""
        with redirect_stdout(io.StringIO()):
            outcomes, _ = audit_returns("train", self.data, sample=2)
        visible = outcomes["visible"]
        self.assertGreater(visible.replayed, visible.primary_questions)

    def test_export_corruption(self) -> None:
        """Detect a changed target even when the source falls outside the sample."""
        path = self.root / "train.pairs.tsv"
        rows = path.read_text(encoding="utf-8").splitlines()
        rows[0] = "0\t99999\t0\t0\t0"
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Edited export"):
            audit_returns("train", self.data, sample=0)
