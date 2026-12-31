"""Compare the independent compact verifier with every bit of known fixtures."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.replies.joint.audit import audit
from ai.training.prose.overlap.replies.joint.run import prepare
from ai.training.prose.overlap.replies.joint.test_joint import ALPHA, fixture
from ai.training.prose.overlap.run import compile_scan


class Compact(unittest.TestCase):
    """Reject a changed evidence file independently of the projection method."""

    def test_agrees(self) -> None:
        """Check the direct witness, then change each cell bit independently."""
        with TemporaryDirectory() as temp:
            stage = Path(temp)
            (stage / "collections").mkdir()
            (stage / "replies" / "joint").mkdir(parents=True)
            prepare(fixture(stage), ALPHA, stage)
            subprocess.run(
                [compile_scan("collections/observe", stage), stage / "text", stage],
                check=True,
            )
            audit(stage / "text", stage, pilot=True)
            command = [compile_scan("replies/joint/bounded", stage), stage]
            subprocess.run(command, check=True)
            for name, width in (("orders", 20), ("cross", 40)):
                bits = stage / (name + ".cells")
                initial = bits.read_bytes()
                for i in range(width):
                    row = bytearray(initial)
                    row[i // 8] ^= 1 << (i % 8)
                    bits.write_bytes(row)
                    result = subprocess.run(command, check=False, capture_output=True)
                    self.assertNotEqual(result.returncode, 0)
                bits.write_bytes(initial)
            subprocess.run(command, check=True)
