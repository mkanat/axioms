# ruff: file-ignore[pytest-unittest-assertion]
"""Equal shared spellings need not have the same order or displacement."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import ledger, positions, prepare
from ai.training.simple.align.test_align import data


class TestPlacement(unittest.TestCase):
    """Compare a witness against its exact reverse, with different unshared words."""

    def test_counter(self) -> None:
        """Split the top credit by all tied alternatives and the pair credit per question."""
        t = positions.Totals()
        t.add(3, [3, 2, 2], 0.0)
        t.add(1, [2, 1], 0.5)
        self.assertEqual(t.credit, 0.5)
        self.assertEqual(t.ties_at_top, 1)
        self.assertAlmostEqual(t.pair_credit, 2.5 / 3 + 0.25)
        self.assertAlmostEqual(t.chance, 1 / 4 + 1 / 3)
        self.assertEqual(t.above_reflected, 0.5)
        self.assertEqual(t.below_reflected, 0.5)

    def test_displacement(self) -> None:
        """Each candidate shares exactly three words, regardless of the projection."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            work = root / "work"
            data(root, "train", "en", ["decoy unrelated prose with rain snow ice"])
            data(root, "train", "simple", ["sound unrelated prose corn"])
            data(root, "dev", "en", ["true topic given as ice snow rain"])
            data(root, "dev", "simple", ["new unknown reference says ice snow rain"])
            folder = prepare.prepare("dev", root, work)
            prepare.write(folder, prepare.compile_program("match", work))
            ledger.export("dev", work)
            positions.run("dev", work, root)
            with (folder / "positions.tsv").open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            for mode in positions.PROJECTIONS:
                subset = {
                    r["rule"]: r
                    for r in rows
                    if r["projection"] == mode
                    and r["cohort"] == "same"
                    and r["condition"] == "spelling"
                }
                for key in ("shift", "near", "signed_near", "order", "adjacent"):
                    self.assertEqual(float(subset[key]["credit"]), 1)
                for key in ("reflected", "reverse_near", "opposite_order"):
                    self.assertEqual(float(subset[key]["credit"]), 0)
                self.assertEqual(float(subset["visible"]["credit"]), 0.5)
                self.assertEqual(float(subset["length"]["chance"]), 0.5)
