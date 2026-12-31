# ruff: file-ignore[pytest-unittest-assertion]
"""The declaration order alone resolves equal development scores."""

from __future__ import annotations

import subprocess
import unittest

from ai.training.prose.joint.publish import header, selection, winner
from ai.training.prose.joint.run import program


class Publish(unittest.TestCase):
    """Small selection examples deliberately place larger scores out of order."""

    @staticmethod
    def test_reader() -> None:
        """Exercise the borrowed reader, End, ties and unknown replacements."""
        subprocess.run([program("example_test")], check=True)

    def test_first_tie(self) -> None:
        """Keep the first maximum while comparing counts as integers."""
        rows = [
            {"group": "gap", "horizon": "6", "method": name, "all_after": count}
            for name, count in (("last_free", "9"), ("deep", "10"), ("strict", "10"))
        ]
        self.assertEqual(winner(rows, "gap", "6"), "deep")

    def test_group_and_horizon(self) -> None:
        """Choose four distinct rules and two precedence orders."""
        rows = [
            {"group": g, "horizon": h, "method": m, "all_after": str(n)}
            for g, h, m, n in (
                ("rare", "6", "anywhere", 7),
                ("gap", "1", "wide", 49),
                ("rare", "1", "agree", 34),
                ("gap", "6", "main", 9),
                ("both", "1", "gap_first", 60),
                ("both", "6", "rare_first", 13),
                ("rare", "6", "extension", 12),
            )
        ]
        chosen = selection(rows)
        self.assertEqual(chosen, ["agree", "wide", "extension", "main"])
        source = header(chosen, rows)
        self.assertIn("selected_next{agree, ::gap::wide, gap_first}", source)
        self.assertIn("selected_six{extension, ::gap::main, rare_first}", source)
