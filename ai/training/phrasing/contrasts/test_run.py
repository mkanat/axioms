"""Test a tiny contrast with disjoint titles, words and observed positions."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import override

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus
from ai.training.phrasing.contrasts.learn import infer
from ai.training.phrasing.contrasts.position import Slot, extract, pair, unseen
from ai.training.phrasing.contrasts.run import prompts, proposals
from ai.training.phrasing.contrasts.score import Choice, tally
from ai.training.subjects.case import read, write


class TestPlacements(unittest.TestCase):
    """Use two novel placements and 24 independent examples."""

    @override
    def setUp(self) -> None:
        """Write enough filler for the two centers to meet the frequency bound."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        rows = {
            "Alpha": "known Alpha copper .",
            "Bravo": "known Bravo saffron .",
            "Filler": "filler " * 30000,
        }
        for i in range(12):
            rows[f"Reed{i}"] = f"Reed{i} copper ."
            rows[f"Vale{i}"] = f"Vale{i} saffron ."
            rows[f"News{i}"] = f"was covered by Reed{i} ."
            rows[f"Note{i}"] = f"was colored by Vale{i} ."
        src = folder / "train.txt"
        src.write_text("\n".join(rows.values()) + "\n", encoding="utf-8")
        (folder / "train.titles").write_text("\n".join(rows) + "\n", encoding="utf-8")
        build(src, folder / "index")
        write(folder)
        self.book = Corpus(folder)
        self.case = read(folder, len(self.book.table.words))
        heldout = folder / "test.txt"
        heldout.write_text(
            "was covered by Alpha .\nwas colored by Bravo .\nwas covered by Reed1 .\n",
            encoding="utf-8",
        )
        self.slots = list(extract(heldout, self.book, self.case))

    def test_extract(self) -> None:
        """Drop the third completion because it was already observed in training."""
        self.assertEqual([s.title for s in self.slots], ["alpha", "bravo"])
        first, other = self.slots
        self.assertTrue(unseen(self.book.table, first, other))
        familiar = Slot(2, 3, other.phrase, "reed1", 1)
        self.assertFalse(unseen(self.book.table, first, familiar))

    def test_pair(self) -> None:
        """Allow no reuse, no repeated middle and no large frequency mismatch."""
        table = self.book.table
        first, other = self.slots
        self.assertEqual(len(list(pair(table, self.slots * 2))), 1)
        self.assertFalse(list(pair(table, [first, other._replace(row=0)])))
        self.assertFalse(list(pair(table, [first, other._replace(frequency=100)])))
        self.assertFalse(
            list(pair(table, [first, other._replace(phrase=first.phrase)]))
        )

    def test_donor(self) -> None:
        """Infer new spellings and demonstrate that exchanging them swaps the wins."""
        groups = list(pair(self.book.table, self.slots))
        blocked = {"alpha", "bravo"}
        learned = [infer(self.book, self.case, t, blocked) for t in prompts(groups)]
        self.assertEqual([d.ranked for d in learned], [["copper"], ["saffron"]])
        rows = list(proposals(self.book, learned))
        results = [
            Choice({k: str(v) for k, v in row.items()}, {"heading": s.title})
            for row, s in zip(rows, self.slots, strict=True)
        ]
        self.assertEqual(tally(results, "inferred")["both"], 1)
        self.assertEqual(tally(results, "visible")["tied"], 2)
        self.assertEqual(tally(results, "rotated")["reversed"], 1)
        reduced = infer(self.book, self.case, learned[0].question, blocked | {"reed1"})
        self.assertEqual(reduced.count, 11)
        self.assertFalse(reduced.ranked)
