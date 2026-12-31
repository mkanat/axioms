# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise a one-off request from new collections with no reference files."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.unpaired.example import demonstrate, training
from ai.training.editions.unpaired.test_pipeline import example


class NewCollections(unittest.TestCase):
    """Exercise the same public writer on independently presented columns."""

    def test_raw_lines(self) -> None:
        """Recover a second vote from an unordered collection, then write to End."""
        log = io.StringIO()
        with TemporaryDirectory() as tmp, redirect_stdout(log):
            root = Path(tmp)
            files = (root / "source.txt", root / "target.txt")
            for file, side, indices in zip(
                files, ("bbe", "ylt"), (range(192), range(191, -1, -1)), strict=True
            ):
                text = "".join(example(i, side, "train") for i in indices)
                file.write_text(text.upper().replace(" .", "."), encoding="utf-8")
            recovered = training(files, "second", root)
            demonstrate(recovered, root, example(0, "bbe", "dev"), "", trace=True)
        self.assertIn(example(0, "ylt", "dev").strip() + " [End]", log.getvalue())
        self.assertIn("exchange waveaa for greetaa", log.getvalue())


if __name__ == "__main__":
    unittest.main()
