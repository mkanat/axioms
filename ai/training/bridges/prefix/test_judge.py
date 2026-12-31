"""Check that holding back alternatives survives shuffling and reconstruction."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Use only unittest.

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.bridges.prefix.judge import Passage, decisions, packets, present


class Displays(unittest.TestCase):
    """Check reader assignment and lossless storage."""

    @property
    def rows(self) -> set[Passage]:
        """Make three interchangeable displays per opening."""
        return {
            Passage(first, last)
            for first in ("one", "two", "three")
            for last in ("cat", "dog", "bird")
        }

    def test_separate_readings(self) -> None:
        """Each reader sees at most one proposal for an opening."""
        for name in ("a", "b"):
            groups = packets(self.rows, name, parts=5)
            displayed = Counter()
            for part in groups.values():
                openings = [line.split("\t")[1] for line in part]
                self.assertEqual(len(set(openings)), len(openings))
                displayed.update(part)
            self.assertEqual(displayed, Counter(x.show() for x in self.rows))
        with self.assertRaises(ValueError):
            packets(self.rows, "a", parts=2)

    def test_reconstruction(self) -> None:
        """Preserve independent labels and fail on missing or altered prompts."""
        with TemporaryDirectory() as base:
            folder = Path(base)
            saved = folder / "ratings.tsv"
            present(self.rows, gather=False, folder=folder, parts=3)
            for file in folder.glob("*.tsv"):
                grade = "A" if file.name.startswith("a") else "G"
                lines = [
                    f"{q.split()[0]}\t{grade}\n"
                    for q in file.read_text(encoding="utf-8").splitlines()
                ]
                file.with_suffix(".ratings").write_text(
                    "".join(reversed(lines)), encoding="utf-8"
                )
            present(self.rows, gather=True, folder=folder, saved=saved, parts=3)
            self.assertEqual(
                decisions(self.rows, saved), {q.tag(): ("A", "G") for q in self.rows}
            )
            (folder / "a00.tsv").write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                present(self.rows, gather=True, folder=folder, saved=saved, parts=3)
            with self.assertRaises(ValueError):
                decisions(self.rows | {Passage("new", "row")}, saved)
