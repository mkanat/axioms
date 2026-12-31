"""Independently check which position sets can contribute at each size."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from itertools import combinations

from ai.training.prose.overlap.depth.balanced import Masks, Orders, Winners


class BalanceTests(unittest.TestCase):
    """Exhaust each input bit and the assignment order."""

    def test_locations(self) -> None:
        """Keep both designated positions and drop the planned pairs exactly."""
        for n, origin in ((6, 0), (10, 0), (10, 1), (10, 2), (10, 3)):
            masks = Masks(n, origin)
            places = [i for i in range(5) if i != origin]
            groups = (
                set(combinations("1234", 1)),
                *(
                    set(combinations("1234", 2)) - {tuple(x), tuple(y)}
                    for x, y in (("12", "34"), ("13", "24"), ("14", "23"))
                ),
                set(combinations("1234", 3)),
                set(combinations("1234", 2)),
                {tuple("1234")},
            )
            shapes = [
                t
                for k in range(3, 7)
                for t in combinations(range(n), k)
                if t[-1] - t[0] <= 5 and (n == 6 or t[0] < 5 <= t[-1])
            ]
            self.assertEqual(masks.marks(-1), (4, 4, 4, 4, 4, 6, 1))
            for bit, shape in enumerate(shapes):
                extra = tuple(str(j + 1) for j, p in enumerate(places) if p in shape)
                expected = tuple(
                    origin in shape and shape[-1] == 5 and extra in group
                    for group in groups
                )
                self.assertEqual(masks.marks(1 << bit), expected)

    def test_agreement(self) -> None:
        """Retain each exact tie and check reversals across the two openings."""
        a = (3, 1, 0, 2, 2, 4, 1)
        b = (1, 2, 0, 2, 3, 4, 0)
        rank = Orders()
        rank.add([a, b])
        self.assertEqual(rank.points, [1, 0, 0.5, 0.5, 0, 0.5, 1])
        choices = Winners()
        choices.add([a, a, a, b])
        self.assertEqual(choices.wins, [1, 0, 0, 0, 0, 0, 1])
        self.assertEqual(choices.losses, [0, 1, 0, 0, 1, 0, 0])
