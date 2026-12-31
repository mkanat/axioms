# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify matched group sizes and when a withheld association supplies a boundary."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from ai.training.editions.write.books.run import compile_program, manifest
from ai.training.editions.write.books.split import BOOK_SPLITS, partitions


class PartitionTest(unittest.TestCase):
    """Check the partition logic without the downloaded English corpus."""

    def test_groups(self) -> None:
        """Keep each book on one side and reserve one observation on an odd split."""
        names = ["red"] * 5 + ["blue"] * 2 + ["green"] * 3 + ["silver"]
        groups = partitions(names)
        for key, side in groups.items():
            self.assertEqual([side.count(i) for i in (0, 1, 2)], [5, 5, 1])
            if key in BOOK_SPLITS:
                for book in set(names):
                    sections = {
                        min(s, 1) for q, s in zip(names, side, strict=True) if q == book
                    }
                    self.assertEqual(len(sections), 1)
        with self.assertRaises(KeyError):
            partitions(["first"] * 3 + ["second"] * 7)

    def test_exclusion(self) -> None:
        """Put the only two examples of old to young together in one book."""
        data = (
            "old child .\tyoung child .\n"
            "old trees .\tyoung trees .\n"
            "old man .\tyoung woman .\n"
            "old king .\tyoung queen .\n"
        )
        grouping = "".join(
            f"{a} {i} {a} {a} {a} {i % 2}\n" for i, a in enumerate([0, 0, 1, 1])
        )
        with tempfile.TemporaryDirectory() as name:
            p = Path(name)
            exe = compile_program(p)
            (p / "train").write_text(data, encoding="utf-8")
            (p / "groups").write_text(grouping, encoding="utf-8")
            (p / "request").write_text("old trees .\tyoung\n", encoding="utf-8")
            with (p / "manifest.tsv").open("w", encoding="utf-8") as f:
                subprocess.run(
                    [exe, p / "train", p / "groups", p / "request", p, "all"],
                    stdout=f,
                    check=True,
                )
            changes = manifest(p)
            for arm in (
                "raw",
                "first-same1",
                "first-same2",
                "size1",
                "size2",
                "alternate-other1",
                "alternate-same1",
            ):
                self.assertEqual(changes[arm][0], 0)
            for arm in (
                "once",
                "twice",
                "first-other1",
                "first-other2",
                "away1",
                "away2",
            ):
                self.assertEqual(changes[arm][0], 2)
