# ruff: file-ignore[pytest-unittest-assertion]
"""Check simultaneous votes and the alignment of different pairs by Mobility."""

from __future__ import annotations

import unittest
from itertools import product

from ai.training.editions.write.repeat.roles.twins.columns import (
    Locations,
    Table,
    at_least,
    reverse_distance,
    visible,
)
from ai.training.editions.write.reverse.local import START
from ai.training.editions.write.run import END


class Positions(unittest.TestCase):
    """Use independent small sets, including every pattern of three sites."""

    def test_masks(self) -> None:
        """Compare all position sets against direct membership counts."""
        for m in product(range(8), repeat=3):
            n = [sum((x >> i) & 1 for x in m) for i in range(3)]
            self.assertEqual(
                at_least(list(m)), [sum(s >= k for s in n) for k in [1, 2, 3]]
            )

    def test_sides(self) -> None:
        """Only read columns to the left from the draft and to the right from source."""
        offsets = visible(("x", "a", END), ("b", "y", "z"), 0, 1)
        self.assertEqual(offsets, {-2: START, -1: "b", 1: "a", 2: END})
        self.assertEqual(reverse_distance(-6), -2)
        self.assertEqual(reverse_distance(2), 6)
        self.assertEqual(reverse_distance(-4), -4)

    def test_shared(self) -> None:
        """Count simultaneous witnesses separately from individually supported cells."""
        t = Locations()
        for _ in range(2):
            t.enter({-2: "a", 2: "m"})
            t.enter({-2: "n", 2: "b"})
        q = {-2: "a", 2: "b"}
        self.assertEqual(t.votes("column", q), [2])
        self.assertEqual(t.votes("row", q), [4, 0])
        self.assertEqual(t.votes("reflect", q), [0, 0])

    def test_recursion(self) -> None:
        """A partner in another pair can supply support for the new occurrence."""
        t = Table({("x", y) for y in "abcd"})
        for _ in range(2):
            t.sites[("x", "a")].enter({-1: "r", 2: "m"})
            t.sites[("x", "b")].enter({-1: "s", 2: "n"})
            t.sites[("x", "c")].enter({-1: "s", 2: "p"})
            t.sites[("x", "d")].enter({-1: "r", 2: "q"})
        t.align([("x", "a", "b"), ("x", "c", "d")])
        self.assertEqual(t.aligned[("x", "b")], ("b", "c"))
        q = {2: "p"}
        self.assertEqual(t.decide("outside", "x", ("a", "b"), q).word, "a")
        self.assertEqual(t.decide("joined", "x", ("a", "b"), q).word, "b")
        self.assertEqual(t.decide("mismatch", "x", ("a", "b"), q).word, "a")


if __name__ == "__main__":
    unittest.main()
