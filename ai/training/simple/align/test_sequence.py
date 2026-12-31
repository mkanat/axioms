# ruff: file-ignore[pytest-unittest-assertion]
"""Seal every stage without keys, check conflicts and verify the training export."""

from __future__ import annotations

import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import compare, ledger, reciprocal, sequence


def write(folder: Path) -> None:
    """Encode four distinct reciprocal votes with one collision across stages."""
    out = folder / "out"
    out.mkdir(parents=True)
    for mode in sequence.MODES:
        for lang in ("en", "simple"):
            words = array("I", [0]) * ledger.FIELDS * 3
            for i, j, k in ((0, 0, 0), (1, 1, 2), (2, 1, 3), (2, 2, 4)):
                q, d = (i, j) if lang == "en" else (j, i)
                start = q * ledger.FIELDS + 3 * k
                words[start : start + 3] = array("I", [2 << 24, d, 1])
            for i in range(3):
                for k in range(len(ledger.METHODS)):
                    offset = i * ledger.FIELDS + 3 * k
                    if not words[offset]:
                        words[offset + 1] = ledger.MISSING
            (out / f"{mode}.{lang}").write_bytes(words.tobytes())


class TestOrder(unittest.TestCase):
    """Exercise original and secondary reservations on both sides."""

    def test_conflict(self) -> None:
        """A previously reserved endpoint vetoes a change in either direction."""
        rows = sequence.Roster(4)
        self.assertEqual(list(rows.accept([(0, 1)])), [(0, 1)])
        self.assertEqual(list(rows.accept([(0, 0), (1, 1), (2, 2)])), [(2, 2)])
        self.assertEqual(list(rows.accept([(1, 0)], independent=True)), [(1, 0)])
        self.assertEqual(list(rows.accept([(1, 3)])), [(1, 3)])
        changes = reciprocal.Change()
        before = compare.Plan(ledger.Decision(0, ledger.MISSING, 0), mutual=False)
        after = compare.Plan(ledger.Decision(1, 2, 1), mutual=True)
        changes.add(before, after, 2, taken=True)
        self.assertEqual(changes.gain, 1)
        self.assertEqual(changes.corrected, 0)
        changes.add(before, after, 2, taken=False)
        self.assertEqual(changes.corrected, 1)

    def test_anonymous(self) -> None:
        """Force different stages to contribute, then expose the label key."""
        with TemporaryDirectory() as d:
            root = Path(d)
            folder = root / "train"
            write(folder)
            sequence.issue(folder, extra=False)
            self.assertFalse((folder / "key").exists())
            (folder / "key").mkdir()
            for lang in ("simple", "en"):
                (folder / "key" / lang).write_text(
                    "".join(f"train\tsame\t{i}\n" for i in range(3)), encoding="ascii"
                )
            sequence.grade("train", {}, root)
            rows = (root / "train.sequence.pairs.tsv").read_text(encoding="ascii")
            self.assertEqual(rows, "0\t0\t1\t1\t1\n1\t1\t1\t1\t0\n2\t2\t1\t1\t0\n")
