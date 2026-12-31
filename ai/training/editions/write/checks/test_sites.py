# ruff: file-ignore[pytest-unittest-assertion]
"""Verify the separate witness reconstruction with valid and damaged records."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.editions.write.checks.audit import OUT, compile_check
from ai.training.editions.write.checks.sites import COLUMNS, build


class Sites(unittest.TestCase):
    """Build both audit commands on short pairs only."""

    work: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep independent commands and fixtures in one disposable folder."""
        OUT.mkdir(parents=True, exist_ok=True)
        temp = TemporaryDirectory(dir=OUT)
        cls.addClassCleanup(temp.cleanup)
        cls.work = Path(temp.name)
        compile_check(cls.work)
        build(cls.work)

    def validate(self, rows: str, prompt: str) -> dict[str, int]:
        """Check that the writer and the reconstructor agree."""
        p = self.work
        (p / "rows").write_text(rows, encoding="utf-8")
        (p / "input").write_text(prompt, encoding="utf-8")
        reply = subprocess.run(
            [p / "replay", p / "rows"],
            input=prompt,
            capture_output=True,
            text=True,
            check=True,
        )
        (p / "ledger").write_text(reply.stdout, encoding="utf-8")
        result = subprocess.check_output(
            [p / "sites", p / "rows", p / "input", p / "ledger"], text=True
        )
        return dict(zip(COLUMNS, map(int, result.split()), strict=True))

    def test_hidden_insertion(self) -> None:
        """A supplied insertion can make the exposed words identical to a copy."""
        source = "the dog runs home ."
        rows = f"{source}\tthe dog quickly runs home .\n" * 2
        info = self.validate(rows, f"{source}\tthe dog quickly\n")
        self.assertEqual(info["changes"], 1)
        self.assertEqual(info["straddle"], 1)
        self.assertEqual(info["matches"], 1)
        self.assertEqual(info["same_copy"], 1)

    def test_clipped(self) -> None:
        """Count a supplied insertion and a different, clipped expansion separately."""
        source = "the dog runs down the long road home ."
        rows = f"{source}\tthe dog quickly runs down the long road to town .\n" * 2
        info = self.validate(rows, f"{source}\tthe dog quickly\n")
        self.assertEqual(info["repeated"], 1)
        self.assertEqual(info["repeat_distinct"], 0)
        self.assertEqual(info["clipped"], 1)
        self.assertEqual(info["later"], 1)
        self.assertEqual(info["same_copy"], 0)

    def test_wrong_witness(self) -> None:
        """A resolvable site from the wrong source position must fail."""
        p = self.work
        row = "a lazy dog slept .\ta sleepy dog slept .\n"
        self.validate(row * 2, "a lazy dog slept .\ta\n")
        record = (p / "ledger").read_text(encoding="utf-8")
        old = "1,1,0,1,1,1,2,2,"
        self.assertIn(old, record)
        (p / "ledger").write_text(
            record.replace(old, "1,1,0,1,1,0,2,2,"), encoding="utf-8"
        )
        audit = subprocess.run(
            [p / "sites", p / "rows", p / "input", p / "ledger"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(audit.returncode, 0)
        self.assertIn("Wrong witness", audit.stderr)
