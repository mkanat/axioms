# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check counterbalancing and canonical choices on invented data only."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.revisions.continuation.packets import Item, Prompt, save
from ai.training.revisions.continuation.reading import read_table, report


class Readings(unittest.TestCase):
    """Two readers should agree when their side choices are reversed."""

    def test_opposite(self) -> None:
        """Ties and insufficient evidence both earn half credit."""
        x = Prompt(1, 10, 0, 0, 1, "join", (2,), (3,))
        y = Prompt(2, 11, 1, 1, 1, "straight", (2,), (3,))
        examples = [
            Item(
                x,
                "join",
                "A",
                "earlier",
                "new",
                "preferred",
                "other",
                "neither",
                "neither",
            ),
            Item(
                y,
                "straight",
                "B",
                "earlier",
                "new",
                "preferred",
                "other",
                "marked",
                "marked",
            ),
        ]
        with TemporaryDirectory() as temporary:
            path = Path(temporary)
            save(path, examples, Counter())
            for i in (1, 2):
                folder = path / "blind" / str(i)
                ratings = ["item\tflow\tcontinuity\tchoice\treason"]
                for row in read_table(folder / "input.tsv"):
                    side = "A" if row["A"] == "preferred" else "B"
                    ratings.append(f"{row['item']}\tU\tT\t{side}\tExample")
                (folder / "answers.tsv").write_text(
                    "\n".join(ratings) + "\n", encoding="utf-8"
                )
            (path / "results").mkdir()
            with self.assertRaises(FileExistsError):
                save(path, examples, Counter())
            report(path)
            totals = read_table(path / "results" / "preferences.tsv")
            for row in totals:
                if row["group"] != "writers":
                    continue
                self.assertEqual(row["n"], "2")
                if row["reader"] == "pair":
                    self.assertEqual(row["same"], "2")
                elif row["axis"] == "choice":
                    self.assertEqual((row["A"], row["B"]), ("1", "1"))
                    self.assertEqual(row["credit"], "1.000000")
                else:
                    self.assertEqual(row["credit"], "0.500000")
