"""Check occurrence alignment, withholding and exact scoring."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from .discover import RULES, inventory, observe, propose
from .score import outcomes, reference


class DisplacementTest(unittest.TestCase):
    """Use invented minimal examples with known changes."""

    def test_alignment(self) -> None:
        """A donor needs both distances and a shared exterior for full credit."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "train"
            path.write_text(
                "The dog ran .\nA dog quickly ran !\nThe dog very quickly ran !\ncat ran\ncat , ran\n",
                encoding="utf-8",
            )
            short, swap, spans = inventory(path, 128)
            targets, left, _ = observe(path, short, swap, spans)
            self.assertNotIn(("dog", "ran"), targets)
            self.assertNotIn(("cat", "ran"), targets)
            self.assertEqual(left["dog"][("quickly",)].joint, 1)
            self.assertEqual(left["dog"][("quickly",)].exterior, 0)
            self.assertEqual(left["dog"][("very", "quickly")].exterior, 1)
            self.assertEqual(short[("dog", "ran")].left["the"], (0, 2))

    def test_transfer(self) -> None:
        """Only the shared expansion can transfer. Word order matters."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "train"
            out = Path(directory) / "proposals"
            path.write_text(
                "cat ran\ndog ran\ndog very quickly ran\ncat ate\ncat very quickly ate\n",
                encoding="utf-8",
            )
            propose(path, out)
            line = next(
                line
                for line in out.read_text(encoding="utf-8").splitlines()
                if line.startswith("cat\tran\t")
            )
            fields = line.split("\t")[3:]
            self.assertEqual(fields[len(RULES) :], ["very quickly"])
            path.write_text("cat quickly very ran\n", encoding="utf-8")
            actual = reference(path)[("cat", "ran")]
            for _, _, r in outcomes(("cat", "ran"), "1", fields, actual):
                self.assertTrue(r.supported)
                self.assertFalse(r.exact)
