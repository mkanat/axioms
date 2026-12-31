# ruff: file-ignore[pytest-unittest-assertion]
"""Disjoint Masses, equal relationship sets, opposite directions and abstentions."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import (
    compare,
    disjoint,
    ledger,
    positions,
    prepare,
    score,
)
from ai.training.simple.align.test_align import data

PAIRS = [
    ("harbor", "port", 3),
    ("coast", "beach", 4),
    ("place", "region", 5),
    ("corn", "grain", 6),
]


class TestDisjoint(unittest.TestCase):
    """Check the only clues shared across the two resulting alphabets."""

    def test_filter(self) -> None:
        """A spelling playing both roles disqualifies every affected link."""
        more = [*PAIRS, ("region", "state", 8)]
        results = disjoint.tables(dict.fromkeys(("direct", "twice", "supplied"), more))
        self.assertEqual(len(results["direct"]), 3)
        for links in results.values():
            self.assertFalse({x for x, _, _ in links} & {y for _, y, _ in links})
        self.assertTrue(set(results["rotate"]).isdisjoint(results["direct"]))

    def test_blind_direction(self) -> None:
        """The two vocabularies can recover a pair when no original word matched."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            data(root, "train", "en", ["Named test falls east place coast harbor corn"])
            data(
                root,
                "train",
                "simple",
                ["Foreign entity goes west region beach port grain"],
            )
            data(root, "dev", "en", ["City district province near harbor coast place"])
            data(root, "dev", "simple", ["Site can be name port beach region"])
            folder = prepare.prepare("dev", root, work)
            prepare.write(folder, prepare.compile_program("match", work))
            ledger.export("dev", work)
            score.run("dev", root, work)
            masks = {
                lang: positions.active(root, "dev", lang) for lang in prepare.LANGS
            }
            flags = disjoint.tables(
                dict.fromkeys(("direct", "twice", "supplied"), PAIRS)
            )
            disjoint.issue(
                folder, masks, flags, prepare.compile_program("disjoint", work)
            )
            disjoint.grade(folder)
            compare.check(folder, "disjoint")
            for mode in positions.PROJECTIONS:
                analysis = disjoint.Evaluation(folder, mode)
                analysis.grade("direct")
                for lang in prepare.LANGS:
                    key = (mode, "same", lang, "no_literal", "direct")
                    signed = analysis.result[(*key, "signed")]
                    reflected = analysis.result[(*key, "reflected")]
                    word = analysis.result[(*key, "word")]
                    self.assertEqual(signed.mutual_hit, 1)
                    self.assertEqual(signed.unavailable, 1)
                    self.assertEqual(reflected.wins, 0)
                    self.assertEqual(reflected.attempted, 1)
                    self.assertEqual(word.ties, 1)
                    self.assertEqual(word.split_credit, 0.5)
