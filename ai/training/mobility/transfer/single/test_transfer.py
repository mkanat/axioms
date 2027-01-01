"""Check exact thresholds, novelty, held plans and saved judgments."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations
from unittest.mock import patch

from . import common
from .books import threshold
from .common import Training, Use, novelty, table
from .encode import HERE
from .grid import TESTS, size
from .power import design, tail
from .review import ballots


class DesignTests(unittest.TestCase):
    """Use direct enumeration at small sizes and check both tails at larger ones."""

    def test_distribution(self) -> None:
        """Verify the finite tail by counting subsets instead of using the formula."""
        for total in range(1, 9):
            for n in range(1, total + 1):
                samples = list(combinations(range(total), n))
                for errors in range(total + 1):
                    counts = Counter(sum(x < errors for x in s) for s in samples)
                    for k in range(n + 2):
                        f = Fraction(
                            sum(v for j, v in counts.items() if j >= k), len(samples)
                        )
                        self.assertEqual(tail(total, errors, n, k), f)

    def test_comparison(self) -> None:
        """Verify the first rejecting count and family allowance."""
        k, p = design(3591, 640, 9, 10)
        self.assertEqual(k, 46)
        self.assertGreater(tail(3591, 179, 640, 45) * 180, 1)
        self.assertLessEqual(tail(3591, 179, 640, 46) * 180, 1)
        self.assertGreater(float(p), 0.997)

    def test_grid(self) -> None:
        """Check the exact design including tiny censuses."""
        plans = table(HERE / "grid-plan.tsv")
        self.assertEqual(len(plans), 143)
        for r in plans:
            total, n = int(r["inventory"]), int(r["n"])
            self.assertEqual(size(total, second=False), n)
            k, p = design(total, n, TESTS, 20)
            self.assertEqual(k, int(r["reject_at"]))
            self.assertGreaterEqual(p * 10, 9)
        for total in (1, 3, 20, 100, 119, 716, 6071):
            n = size(total, second=True)
            self.assertGreaterEqual(design(total, n, TESTS, 10)[1] * 10, 9)

    def test_confirmation(self) -> None:
        """Check conservative tests in both directions including rounded nulls."""
        for total in [
            3,
            7,
            20,
            *[int(r["inventory"]) for r in table(HERE / "replica-plan.tsv")],
        ]:
            n, k, p, g, s = threshold(total)
            self.assertLessEqual(tail(total, total // 20, n, k) * 200, 1)
            self.assertLessEqual(
                (1 - tail(total, (total + 19) // 20, n, g + 1)) * 200, 1
            )
            self.assertGreaterEqual(min(p, s), 0.9)
            self.assertLess(g, k)

    def test_novelty(self) -> None:
        """Both old neighbors can constitute a new frame."""
        u = Use("book", 14, 1, ("The", "dog", "slept"))
        evidence = Training(
            set(),
            {("the", "cat"), ("cat", "slept"), ("the", "bird"), ("slept", "rat")},
            {("the", "dog", "slept")},
        )
        with patch.object(common, "train", return_value=evidence):
            self.assertEqual(novelty(u, "dog"), "seen")
            self.assertEqual(novelty(u, "cat"), "0")
            self.assertEqual(novelty(u, "bird"), "1")
            self.assertEqual(novelty(u, "rat"), "2")

    def test_ballots(self) -> None:
        """Every display is accounted for, including hidden controls."""
        stages = ["first", "pairs", "grid", "remaining", "books", "replica", "retest"]
        votes = ballots(*stages)
        expected = {r["id"] for stage in stages for r in table(HERE / f"{stage}.tsv")}
        for filename in (
            "controls",
            "books-controls",
            "replica-controls",
            "retest-controls",
        ):
            expected.update((HERE / f"{filename}.txt").read_text().split())
        self.assertSetEqual(expected, set(votes))
        for row in votes.values():
            self.assertFalse({row["a"], row["b"], row["final"]} - set("PFU"))
            if row["a"] == row["b"]:
                self.assertEqual(row["a"], row["final"])

    def test_replication_pairs(self) -> None:
        """Keep new pairs, selected repeats and book IDs separate."""
        discovery = table(HERE / "books.tsv")
        rep = table(HERE / "replica.tsv")
        retest = table(HERE / "retest.tsv")
        words = {r["a"] for r in discovery}
        for r in rep:
            self.assertEqual(r["a"] in words, r["check"].startswith("repeat-"))
        groups = [{r["doc"] for r in data} for data in (discovery, rep, retest)]
        for a, b in combinations(groups, 2):
            self.assertFalse(a & b)
        for rows in (discovery, rep, retest):
            self.assertEqual(
                len(rows), len({(r["doc"], r["a"], r["check"]) for r in rows})
            )
            for r in rows:
                self.assertIn(r["novelty"], {"1", "2"})
