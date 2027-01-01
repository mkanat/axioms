"""Check joint witnesses, projection losses, and paired discrimination."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from itertools import product

from .matrix import DEPTHS, Matrix, Work, decisions, inspect
from .measure import Changes, Coverage, comparisons, groups, index, questions, record


class DepthTest(unittest.TestCase):
    """Queries over tiny rows where direct enumeration is practical."""

    def test_direct_scan(self) -> None:
        """Check all binary origins against short rows with duplicates and edges."""
        rows: list[tuple[str, ...]] = [
            row for n in range(1, 7) for row in product("xy", repeat=n)
        ]
        rows.extend([tuple("xxyxx")] * 3)
        sites = index(rows)
        for mass in "xyz":
            matrix = Matrix(sites[mass])
            for origins in product("xy", repeat=4):
                work = {d: Work() for d in DEPTHS}
                counts = matrix.counts(origins, work)
                self.assertEqual(counts, inspect(rows, mass, origins))
                self.assertEqual(sum(c.witnesses for c in work.values()), sum(counts))
                self.assertEqual(work[2].probes, 4)

    def test_loss_at_every_depth(self) -> None:
        """Every proper projection has the same multiplicities in both populations."""
        for d in (3, 4, 5):
            rows = [tuple(bits) for bits in product("01", repeat=d)]
            even = [r for r in rows if r.count("1") % 2 == 0]
            odd = [r for r in rows if r.count("1") % 2 == 1]
            origins = tuple("0000")
            a = inspect(even, "0", origins)
            b = inspect(odd, "0", origins)
            for mask, (left, right) in enumerate(zip(a, b, strict=True)):
                if mask.bit_count() < d - 1:
                    self.assertEqual(left, right)
            self.assertEqual(
                decisions(a, b, use_counts=True), [0] * (d - 2) + [1] * (6 - d)
            )

    def test_projections(self) -> None:
        """Do not count an absent joint cell when a smaller constraint also failed."""
        origins = tuple("abcd")
        a = inspect([tuple("abx"), tuple("bxc"), tuple("a_xc")], "x", origins)
        b = inspect([tuple("abxc")], "x", origins)
        cost = Work()
        cost.projections(4, a, b)
        self.assertEqual(cost.held_missing, 1)
        self.assertEqual(cost.held_hits, 0)
        self.assertEqual(cost.rival_missing, 0)

    def test_incompatible_sites(self) -> None:
        """Two appearances in one row can supply separate pairs but no triple."""
        row = tuple("ax__xb")
        origins = tuple("_ab_")
        counts = Matrix(index([row])["x"]).counts(origins, {d: Work() for d in DEPTHS})
        self.assertEqual((counts[2], counts[4], counts[6]), (1, 1, 0))

    def test_switches(self) -> None:
        """Prefer the larger joint support even when the pair support was smaller."""
        rows = [tuple(r) for r in ["axy", "by", "yc", "yd", "abx"]]
        origins = tuple("abcd")
        a = inspect(rows, "x", origins)
        b = inspect(rows, "y", origins)
        self.assertEqual(decisions(a, b, use_counts=False), [-1, 1, 1, 1])
        results = comparisons()
        record(results, a, b)
        self.assertEqual(results[("all", "support", 2, 3)], Changes(right=1, gains=1))
        record(results, b, a)
        self.assertEqual(
            results[("all", "support", 2, 5)],
            Changes(right=1, wrong=1, gains=1, losses=1),
        )
        self.assertEqual(results[("all", "support", 4, 5)], Changes(right=1, wrong=1))

    def test_counts(self) -> None:
        """Repeated evidence changes the secondary rule only."""
        rows = [tuple(r) for r in ["abxcd", "abycd", "abycd"]]
        a, b = (inspect(rows, mass, tuple("abcd")) for mass in "xy")
        self.assertEqual(list(groups(a, b)), ["all", "same", "four"])
        self.assertEqual(decisions(a, b, use_counts=False), [0] * 4)
        self.assertEqual(decisions(a, b, use_counts=True), [-1] * 4)

    def test_denominator(self) -> None:
        """Keep one comparison, dropping repeats, unknowns and double witnesses."""
        sites = index([tuple("xxxxxyz")])
        held = [
            tuple(r) for r in ["abxcd", "abycd", "abycd", "abwcd", "uvyab", "uvzab"]
        ]
        coverage, matches = questions(sites, held)
        self.assertEqual(coverage, Coverage(6, 5, 1, 1, 2, 1))
        self.assertEqual(matches, {("y", "z"): [tuple("abcd")]})
