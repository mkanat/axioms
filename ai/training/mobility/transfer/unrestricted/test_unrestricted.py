"""Verify position sampling, novelty diagnostics, blinding and published counts."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from itertools import combinations
from math import comb

from ai.training.mobility.transfer.single.common import table

from .generate import HERE, Inventory, Source, distinct, output, pick, positions
from .novelty import GROUPS, new_pairs
from .packets import questions
from .recheck import marked_samples
from .score import samples


class InventoryTests(unittest.TestCase):
    """Review synthetic boundary cases and the complete saved census."""

    def test_repeated_source(self) -> None:
        """Ensure repeated words only restrict the distinct-source comparison."""
        words = ["A", "dog", "dog", "of", "dog", "leaped", "high", "."]
        fixed = {"dog": "horse", "leaped": "jumped", "high": "low"}
        edits = positions(words, fixed)
        self.assertEqual(edits, (1, 2, 4, 5, 6))
        self.assertEqual(
            output(words, (1, 2, 4), fixed), "A horse horse of horse leaped high ."
        )
        self.assertEqual(
            len({output(words, ix, fixed) for ix in combinations(edits, 3)}), 10
        )
        c = Inventory()
        choice = distinct("book", 7, words, edits, c)
        self.assertEqual(c.rows["adjacent"], 1)
        self.assertEqual(c.choices["distinct"], 3)
        self.assertEqual(c.choices["adjacent"], 3)
        self.assertIsNotNone(choice)
        if choice:
            self.assertEqual((choice.i, choice.j, choice.k), (4, 5, 6))

    def test_sampling(self) -> None:
        """Distinguish equal paragraph probability from equal candidate probability."""
        pool = [Source("first", 0, 3), Source("second", 0, 5)]
        for panel, probability in [("paragraph", 0.5), ("candidate", 1 / 11)]:
            rows = list(pick(pool, panel, 10000, 20270111))
            counts = Counter((r.doc, r.edits) for r in rows)
            self.assertEqual(len(counts), 11)
            self.assertAlmostEqual(
                counts[("first", (0, 1, 2))] / len(rows), probability, delta=0.025
            )
            for source in pool:
                for triple in combinations(range(source.count), 3):
                    p = probability if source.doc == "first" else (1 - probability) / 10
                    self.assertAlmostEqual(
                        counts[(source.doc, triple)] / len(rows), p, delta=0.025
                    )

    def test_offsets(self) -> None:
        """Require both direction and distance, even on a repeated target."""
        witnessed = [[1 << 2, 1 << 5], [1 << 3, 0]]
        self.assertEqual(new_pairs(witnessed, (1, 0), (3, 0), (6, 1)), 1)
        witnessed[0][1] |= 1 << 3
        self.assertEqual(new_pairs(witnessed, (1, 0), (3, 0), (6, 1)), 0)
        self.assertEqual(new_pairs(witnessed, (1, 0), (4, 0), (6, 1)), 2)

    def test_novelty_partition(self) -> None:
        """Every triple belongs to exactly one novelty bin within its population."""
        rows = table(HERE / "novelty.tsv")
        counts = {r["group"]: int(r["choices"]) for r in table(HERE / "coverage.tsv")}
        for group in GROUPS:
            name = "short3" if group == "unrestricted" else group
            self.assertEqual(
                sum(int(r["choices"]) for r in rows if r["group"] == group),
                counts[name],
            )
        self.assertEqual(
            next(
                r["paragraphs"]
                for r in rows
                if r["group"] == "adjacent" and r["new"] == "3"
            ),
            "3166",
        )

    def test_census(self) -> None:
        """Cross-check denominator identities against the independent text count."""
        rows = {r["group"]: r for r in table(HERE / "coverage.tsv")}
        histogram = (
            176187,
            77692,
            59212,
            49934,
            43204,
            35687,
            27769,
            20733,
            14208,
            9441,
            5712,
            3247,
            1848,
            909,
            440,
            202,
            99,
            29,
            13,
            4,
        )
        for k in range(4):
            self.assertEqual(sum(histogram[k:]), int(rows[f"short{k}"]["paragraphs"]))
            self.assertEqual(
                sum(n * comb(i, k) for i, n in enumerate(histogram)),
                int(rows[f"short{k}"]["choices"]),
            )
        self.assertEqual(int(rows["raw3"]["paragraphs"]), 1582106)
        self.assertEqual(int(rows["distinct"]["choices"]), 4923378)
        self.assertEqual(int(rows["adjacent"]["choices"]), 945740)

    def test_packets(self) -> None:
        """Never show two versions of a paragraph to one primary reader."""
        for marked in (False, True):
            keys, packs = questions(marked=marked)
            self.assertEqual(sum(map(len, packs)), len(keys))
            for pack in packs:
                self.assertEqual(len({keys[k][0] for k in pack}), len(pack))

    def test_marked(self) -> None:
        """Repeat every draw under the marked rubric with fresh readers."""
        draws = samples()
        repeated = marked_samples(draws)
        self.assertEqual(sum(map(len, repeated.values())), 10000)
        for panel in ("paragraph", "candidate", "raw", "single0", "single1", "single2"):
            self.assertEqual(len(draws[panel]), len(repeated[panel]))
        self.assertEqual(len(repeated["paragraph_control"]), 1000)
        self.assertEqual(len(repeated["raw_control"]), 500)

    def test_replay(self) -> None:
        """Reconcile complete judgments and selection sizes before reporting."""
        draws = samples()
        for label, n in [
            ("paragraph", 2000),
            ("candidate", 2000),
            ("raw", 1500),
            ("book", 1914),
        ]:
            self.assertEqual(len(draws[label]), n)
            for d in draws[label]:
                self.assertEqual(len(set(d["edits"].split(","))), 3)
                self.assertNotEqual(d["id"], d["source"])
        self.assertEqual(len({d["doc"] for d in draws["book"]}), 1914)
        for k in range(3):
            self.assertEqual(len(draws[f"single{k}"]), 1000)
        lookup = {(r["panel"], r["draw"]) for r in table(HERE / "sample-novelty.tsv")}
        self.assertEqual(
            lookup,
            {
                (p, r["draw"])
                for p in ("paragraph", "candidate", "book")
                for r in draws[p]
            },
        )


if __name__ == "__main__":
    unittest.main()
