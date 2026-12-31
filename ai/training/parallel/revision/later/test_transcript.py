"""Checks independent of the held-out requests."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from itertools import permutations, product

from ai.training.parallel.revision.later.transcript import follow, make
from ai.training.parallel.revision.signals import Signal

TERMS = ("accepted", "refused", "approved", "declined")


class ExchangeTests(unittest.TestCase):
    """Vary row order, sign, pairing, Mass and depth."""

    def test_orders(self) -> None:
        """Every ordering gives the same result."""
        for rows in permutations(make(TERMS, depth=1)):
            for marker, direction in zip(TERMS[2:], (1, -1), strict=True):
                s = Signal(TERMS[0], TERMS[1], marker)
                self.assertEqual(follow(rows, s, depth=1), 2 * direction)
                self.assertEqual(follow(rows, s, depth=1, absolute=True), 0)

    def test_chain(self) -> None:
        """Both directions and every one-to-one assignment work without word meanings."""
        for words in permutations(("ba", "zo", "fi", "lu"), 4):
            labels = (words[0], words[1], words[2], words[3])
            for depth, flip, reverse in product((1, 2), (False, True), (False, True)):
                rows = make(labels, depth=depth, flip=flip, reverse=reverse)
                missing = make(labels, depth=depth, remove=True)
                for marker, direction in zip(labels[2:], (1, -1), strict=True):
                    s = Signal(words[0], words[1], marker)
                    want = (-2 if reverse else 2) * direction
                    self.assertEqual(follow(rows, s, depth=depth), want)
                    self.assertEqual(follow(rows, s, depth=depth - 1), 0)
                    self.assertEqual(follow(missing, s, depth=depth), 0)
                    self.assertEqual(follow(rows, s, depth=depth, absolute=True), 0)
