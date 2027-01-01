"""Check comparability of the saved scores without rereading any corpus."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import csv
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
type Record = dict[str, str]


def records(path: str) -> list[Record]:
    """Read the artifact as shipped."""
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Reports(unittest.TestCase):
    """Keep the same questions, folds and paired transitions across comparisons."""

    def test_depth(self) -> None:
        """Account for every transition as depth increases."""
        table = {
            (r["sample"], r["panel"], r["group"], r["mode"], r["depth"]): r
            for r in records("depth/scores.tsv")
            if int(r["depth"]) == int(r["baseline"]) + 1
        }
        for (sample, panel, group, mode, d), r in table.items():
            if d == "2":
                continue
            previous = table[(sample, panel, group, mode, str(int(d) - 1))]
            for label, new, improved, worse in (
                ("right", "new_right", "gains", "losses"),
                ("wrong", "new_wrong", "losses", "gains"),
            ):
                self.assertEqual(
                    int(r[label]) - int(previous[label]),
                    int(r[new]) + int(r[improved]) - int(r[worse]),
                )
            self.assertEqual(
                int(previous["abstain"]) - int(r["abstain"]),
                int(r["new_right"]) + int(r["new_wrong"]),
            )

    def test_dictionary(self) -> None:
        """Partition each comparison by the number of noun senses, conserving answers."""
        full = [
            r
            for r in records("meaning/choices.tsv") + records("meaning/extension.tsv")
            if r["sample"] == "large"
            and r["subset"] == "all"
            and r["test"] in {"close", "first"}
        ]
        table = {
            (r["panel"], r["test"], r["method"], r["subset"]): r
            for r in records("ambiguity.tsv")
        }
        self.assertEqual(len(full), 50)
        for r in full:
            key = r["panel"], r["test"], r["method"]
            self.assertEqual(r, table[(*key, "all")])
            for field in ("n", "right", "ties", "gained", "lost"):
                self.assertEqual(
                    int(r[field]),
                    sum(
                        int(table[(*key, k)][field]) for k in ("equal", "more", "fewer")
                    ),
                )

    def test_uses(self) -> None:
        """Confirm the first batch independently and check identical question counts."""
        original = records("uses/results/books.tsv")
        repeat = records("uses/results/replicate.tsv")
        self.assertEqual(len(repeat), 3 * len(original))
        for row, record in zip(original, repeat[: len(original)], strict=True):
            self.assertEqual(row["source"], "books")
            self.assertEqual(record["batch"], "0")
            for key in row.keys() - {"source"}:
                self.assertEqual(row[key], record[key])
        totals: Counter[tuple[str, str, str]] = Counter()
        for r in repeat:
            totals[(r["batch"], r["rule"], r["subset"])] += int(r["n"])
        for (_, _, subset), n in totals.items():
            self.assertEqual(n, 9661 if subset == "all" else 3859)

    def test_confidence(self) -> None:
        """Adding agreement checks can only remove decisions."""
        table = {
            (r["fold"], r["subset"], r["rule"]): r
            for r in records("uses/results/consensus.tsv")
        }
        for (fold, subset, name), r in table.items():
            if name == "joint":
                for k in ("answered", "correct"):
                    both = int(table[(fold, subset, "both")][k])
                    self.assertLessEqual(both, int(r[k]))
                    self.assertLessEqual(int(table[(fold, subset, "cross")][k]), both)
