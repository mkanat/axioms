# ruff: file-ignore[pytest-unittest-assertion]
"""Validate matched counts against all 243 binary-group outcome configurations."""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from unittest import TestCase

from ai.training.prose.joint.slot.check.same_mass import Record, collect


class MatchedTests(TestCase):
    """Reconstruct paired events and group comparisons directly."""

    def test_enumerated(self) -> None:
        """Enumerate every assignment for two supported and three missing pages."""
        for answer in product(range(3), repeat=5):
            observations = [
                Record(i, 0, i, 11, 4, 13, 14, int(i < 2), v)
                for i, v in enumerate(answer)
            ]
            result = collect(observations, "f_d")
            left, right = answer[:2], answer[2:]
            pairs = list(product(left, right))
            self.assertEqual(result["pairs"], len(pairs))
            self.assertEqual(result["largest"], len(pairs))
            net = Fraction()
            for n, label in ((1, "f"), (2, "z")):
                margin = Fraction(left.count(n), len(left)) - Fraction(
                    right.count(n), len(right)
                )
                net += margin if n == 1 else -margin
                self.assertEqual(result[label + "_up"], int(margin > 0))
                self.assertEqual(result[label + "_down"], int(margin < 0))
                self.assertEqual(
                    result[label + "_up_pairs"], sum(x == n != y for x, y in pairs)
                )
                self.assertEqual(
                    result[label + "_down_pairs"], sum(y == n != x for x, y in pairs)
                )
            self.assertEqual(result["net_up"], int(net > 0))
            self.assertEqual(result["net_down"], int(net < 0))

    def test_first(self) -> None:
        """An article cannot supply both sides of one comparison."""
        a = Record(0, 0, 0, 9, 4, 8, 7, 1, 1)
        b = a._replace(i=1, positive=0, answer=2)
        c = b._replace(i=2, article=1)
        self.assertEqual(collect((a, b), "f_d")["matched_groups"], 0)
        both = collect((a, b, c), "f_d")
        self.assertEqual(
            (both["pairs"], both["kept_missing"], both["raw_missing"]), (1, 1, 2)
        )

    def test_constraints(self) -> None:
        """Altering U or Z prevents matching only under the corresponding control."""
        a = Record(0, 0, 0, 9, 4, 8, 7, 1, 1)
        b = Record(1, 0, 1, 9, 4, 8, 7, 0, 1)
        for field in ("u", "z"):
            other = b._replace(u=17) if field == "u" else b._replace(z=17)
            self.assertEqual(collect((a, other), "f_d")["pairs"], 1)
            self.assertEqual(collect((a, other), "f_d_" + field)["pairs"], 0)
        for altered in (b._replace(f=15), b._replace(d=3)):
            self.assertEqual(collect((a, altered), "f_d")["pairs"], 0)
