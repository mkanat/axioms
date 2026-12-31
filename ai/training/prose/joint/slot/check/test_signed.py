# ruff: file-ignore[pytest-unittest-assertion]
"""Test signed conditions, exposure and score directions on small paragraphs."""

from __future__ import annotations

from unittest import TestCase

from ai.training.prose.joint.slot.check.masks import mask, positions
from ai.training.prose.joint.slot.check.replay import Book
from ai.training.prose.joint.slot.check.scores import Counts, clear, seen
from ai.training.prose.joint.slot.check.signed import groups, supported


class SignedTests(TestCase):
    """Use the same alphabet in different positions to discriminate the tests."""

    def test_collection(self) -> None:
        """Different paragraphs can satisfy all positions with no continuous match."""
        b = Book([(1, (1, 7, 8, 4)), (2, (2, 3, 4))])
        q = (1, 2, 3)
        flags = groups(3, mask(b, positions(b), q, 4))
        self.assertTrue(
            {"all_signed", "primary_supported", "two_supported", "original_only"}
            <= flags
        )
        self.assertNotIn("continuous", flags)
        self.assertFalse(seen(b, (*q, 4)))

    def test_reverse_sign(self) -> None:
        """Moving the endpoint from last to first swaps the signs."""
        b = Book([(0, (4, 3, 2, 1))])
        flags = groups(3, mask(b, positions(b), (1, 2, 3), 4))
        self.assertTrue({"reversed", "negative_only", "nearest_missing"} <= flags)
        self.assertNotIn("continuous", flags)

    def test_reorder(self) -> None:
        """Retain the nearest position when reversing the rest."""
        b = Book([(0, (2, 1, 3, 4))])
        flags = groups(3, mask(b, positions(b), (1, 2, 3), 4))
        self.assertTrue({"reordered_only", "nearest", "primary_missing"} <= flags)
        self.assertNotIn("final_two", flags)
        self.assertNotIn("continuous", flags)

    def test_one(self) -> None:
        """One preceding Mass gives no gap between separate and joint evidence."""
        b = Book([(0, (1, 2, 3, 4))])
        flags = groups(1, mask(b, positions(b), (3,), 4))
        self.assertTrue({"nearest", "all_signed", "continuous"} <= flags)
        self.assertNotIn("primary_supported", flags)
        self.assertNotIn("primary_missing", flags)

    def test_crossing(self) -> None:
        """Several rows on one article must still stop at paragraph boundaries."""
        b = Book([(8, (1, 2)), (8, (3, 4))])
        available = positions(b)
        self.assertFalse(available(2, 3, 2))
        self.assertFalse(available(1, 3, 3))
        self.assertTrue(clear(b, (1, 2, 3)))

    def test_long_overlap(self) -> None:
        """The complete short paragraph or a 32-position prefix suffices for overlap."""
        sample = tuple(range(1, 33))
        b = Book([(8, sample)])
        self.assertFalse(clear(b, sample[2:6]))
        self.assertFalse(clear(b, (9, *sample, 5)))
        self.assertTrue(clear(b, (9, *sample[1:], 5)))

    def test_margins(self) -> None:
        """Zero crossed observations and repeated positions in both cells are required."""
        self.assertTrue(supported((3, 2, 0, 0)))
        self.assertFalse(supported((3, 2, 1, 0)))
        self.assertFalse(supported((3, 1, 0, 0)))
        self.assertFalse(supported((3, 3, 0, 1)))

    def test_equal_change(self) -> None:
        """A net zero on an article still has both a gain and a loss."""
        sample = Counts()
        sample.add(2, (0,), (0,), (-1,))
        sample.add(2, (4,), (2,), (4,))
        sample.add(3, (4,), (4, 3), (4, 2))
        self.assertEqual(sample.record(), (3, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0))
