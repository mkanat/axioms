"""Check the interpretation of the new criterion independently of Brown."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from .prepare import Question, line, panels
from .score import ballot, compare, disputed, passed


class LogicalTest(unittest.TestCase):
    """Exercise the blind review and paired score."""

    def test_deal(self) -> None:
        """Cover each text once per panel while separating alternatives."""
        shown = {str(i): line("Let them walk .", 2, str(i)) for i in range(12)}
        groups = panels(shown)
        for panel in "AB":
            assignments = [v for k, v in groups.items() if k.startswith(panel)]
            self.assertEqual(
                sorted(k for group in assignments for k in group), sorted(shown)
            )
            self.assertEqual(max(map(len, assignments)), 1)

    def test_blocks(self) -> None:
        """Catch a lost grade even if another block is too long."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "votes"
            path.write_text("001 YYYYYYYYYY\n002 GU\n", encoding="utf-8")
            self.assertEqual(ballot(path, 12), "Y" * 10 + "GU")
            path.write_text("001 YYYYYYYYY\n002 YGU\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "001"):
                ballot(path, 12)

    def test_disagreements(self) -> None:
        """Send uncertainty and differences in acceptance for review."""
        self.assertTrue(passed(None, {}))
        self.assertFalse(passed("a", {"a": "U"}))
        self.assertFalse(disputed("G", "M"))
        for vote in "YGMU":
            self.assertTrue(disputed(vote, "U"))
            self.assertEqual(disputed("Y", vote), vote != "Y")

    def test_paired(self) -> None:
        """Tie an acceptable alternative with an exact match."""
        questions = [
            Question("doc", (x, y), "same")
            for x, y in [(None, "y"), ("n", "y"), ("n", "n")]
        ]
        out = StringIO()
        with redirect_stdout(out):
            compare(questions, {"y": "Y", "n": "M"}, "one", "near")
        self.assertTrue(out.getvalue().startswith("one near 3 2 1 0 1 1 1 1 0 0 "))
