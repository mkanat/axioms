# ruff: file-ignore[pytest-unittest-assertion]
"""A spelling inside a longer word is absent for this purpose."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.order.delete.words import unknown


class Tokens(unittest.TestCase):
    """Require complete Masses in the projected short stream."""

    def test_literal(self) -> None:
        """Check punctuation, substrings, offsets and both teaching files."""
        with TemporaryDirectory() as name:
            d = Path(name)
            labels = d / "labels"
            labels.write_text(
                "0\tcat\tcat table\n1\t17\t17 times\n2\t.\tcat .\n3\train\thard rain\n",
                encoding="utf-8",
            )
            base = d / "teach"
            base.write_text("caterpillar .\t17 17 7 7\n", encoding="utf-8")
            extra = d / "more"
            extra.write_text(
                "this is a much longer description containing the word rain\t0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",
                encoding="utf-8",
            )
            self.assertEqual(unknown(labels, [base]), {"cat", "17", "rain"})
            self.assertEqual(unknown(labels, [base, extra]), {"cat", "17"})
