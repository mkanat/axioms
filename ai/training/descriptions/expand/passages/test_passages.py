# ruff: file-ignore[pytest-unittest-assertion]
"""Verify deduplication and scoring without opening real articles."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import cards, cycle, judge, panel, readings
from ai.training.descriptions.expand.passages import study


def invented(i: int) -> cycle.Question:
    """Create two matched conditions and three different length decisions."""
    proposals = {}
    for name, extension in (
        ("plain_once", "old"),
        ("aligned_once", "new"),
        ("reciprocal", "six of the best examples ."),
        ("reciprocal_once", "six of the best examples ."),
        ("reciprocal_again", "six of the best examples . then seventeen ."),
    ):
        answer = cards.Answer(
            str(i),
            8,
            "limit" if name == "reciprocal" else "end",
            tuple(extension.split()),
        )
        proposals[name] = cycle.Reply(answer, frozenset({4}))
    opening = (str(i // 2), *("a",) * 7)
    return cycle.Question(i, ["broad", "moved"], ("new",), opening, proposals)


class TestPassages(unittest.TestCase):
    """Read an entire chain of small displays and controls twice."""

    def test_packet(self) -> None:
        """No reader should see two versions of an article or any source identity."""
        pool = [invented(i) for i in range(16)]
        selection = study.sample(pool, size=3)
        self.assertEqual(selection, study.sample(list(reversed(pool)), size=3))
        self.assertEqual(len({q.p for _, q in selection.values()}), 6)
        items = list(study.controls())
        self.assertEqual(len(items), 12)
        for g, q in selection.values():
            article = judge.Article(q.n, (), q.d, (*q.p, "new"), q.n)
            offers = list(study.display(g, q, article))
            self.assertEqual(offers[1].code(), offers[-1].code())
            self.assertNotEqual(offers[2].code(), offers[3].code())
            items.extend(offers)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            study.issue(root, items)
            for reader in panel.panelists():
                packet = (root / "packets" / (reader + ".tsv")).read_text(
                    encoding="utf-8"
                )
                rows = [line.split("\t") for line in packet.splitlines()]
                self.assertEqual(len({row[1] for row in rows}), len(rows))
                self.assertTrue(all(len(row) == 4 for row in rows))
                (root / "responses" / (reader + ".tsv")).write_text(
                    "".join(f"{row[0]}\t11U\n" for row in rows), encoding="utf-8"
                )
            archive = readings.package(root)
            ratings = readings.unpack(archive, items, panel.distribute(items))
            self.assertEqual(len(ratings), 12 + 5 * 6)
            study.report(root, items, ratings)
            with (root / "paired.tsv").open(encoding="ascii") as stream:
                for row in csv.DictReader(stream, delimiter="\t"):
                    self.assertEqual(row["n"], "3")
                    if row["field"] in {"plausible_extra", "added_without_number"}:
                        self.assertEqual(row["both"], "3")

    def test_digits(self) -> None:
        """Separate a fresh number, a repeated number, and an explicit conflict."""
        data = list(study.controls())
        a, b = data[7], data[-2]
        left = study.flags(readings.Reading(a, "11U", "10U"))
        right = study.flags(readings.Reading(b, "10C", "10S"))
        self.assertTrue(left["added_without_number"])
        self.assertTrue(right["plausible_conflict"])
        self.assertTrue(right["new_number"])


if __name__ == "__main__":
    unittest.main()
