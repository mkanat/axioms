# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the counterexamples and finite checks."""

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.prose.paths.cycles import Fate, follow, place
from ai.training.prose.paths.finite import check, compare_costs, rights, vote
from ai.training.prose.paths.matrix.closure import least, small
from ai.training.prose.paths.matrix.verify import binary_cases
from ai.training.prose.paths.nested import fate
from ai.training.prose.paths.sample import MISSING, Step


class PathTest(unittest.TestCase):
    """Small fixtures independent of the shared prose index."""

    def test_whole(self) -> None:
        """Whole tie after extending the voting horizon."""
        rows = ["xauvwyzt", "xabcdefg", "xabcdefh"]
        self.assertEqual(vote(rows, "x", whole=True), "abcdef")
        self.assertEqual(vote(rows, "xa", whole=True), "uvwyzt")

    def test_short(self) -> None:
        """Reopening Short applies a new tie comparison."""
        rows = ["xab", "xac", "uac"]
        self.assertEqual(vote(rows, "x", whole=False, short=True), "ab.")
        self.assertEqual(vote(rows, "xa", whole=False), "b.")
        self.assertEqual(vote(rows, "xa", whole=False, short=True), "c.")

    def test_cycle(self) -> None:
        """The original sites disappear once the earliest site cannot survive."""
        rows = ["a" * 10, "a", "a"]
        for length in range(1, 21):
            for whole in (False, True):
                self.assertEqual(vote(rows, "a" * length, whole=whole, k=3), "a" * 6)
        self.assertEqual(vote(rows, "a" * 10, whole=True), ".")
        self.assertEqual(vote(rows, "a" * 11, whole=False), ".")

    def test_events(self) -> None:
        """A single initial reset and then two more changes suffice."""
        rows = ("xysa", "sab", "bc", "cd")
        sites = rights(rows)
        self.assertEqual(check(rows, sites, set(sites), "xysa", "bcd"), (0, 1))
        self.assertEqual(check(rows, sites, set(sites), "ysa", "b"), (0, 3))
        self.assertEqual(check(rows, sites, set(sites), "sa", "b"), (1, 3))

    def test_long(self) -> None:
        """Twenty seven-position segments touching at consecutive boundaries."""
        sequence = "".join(chr(1000 + i) for i in range(121))
        sites = rights(tuple(sequence[i : i + 7] for i in range(0, 120, 6)))
        widths = [1] + list(range(2, 8)) * 20
        for step in (1, 6):
            self.assertTrue(
                compare_costs(sequence[0], sequence[1:], set(sites), widths, step)
            )
        self.assertFalse(
            compare_costs(sequence[0], sequence[1:], set(sites), widths, 7)
        )

    def test_join(self) -> None:
        """Two short sequences can together prove an infinite continuation."""
        edges: dict[tuple[int, ...], tuple[int, tuple[int, ...]]] = {}
        place(edges, (1,), (Step(2, 1, 1, 1), Step(3, 1, 1, 1)))
        self.assertEqual(follow((1,), edges, {}), Fate("unresolved", 2))
        place(edges, (3,), (Step(2, 1, 1, 1),))
        self.assertEqual(follow((1,), edges, {}), Fate("cycle", 1, 2, (2,)))
        with self.assertRaisesRegex(ValueError, "Conflicting choices"):
            place(edges, (3,), (Step(0, 1, 0, 0),))

    def test_matrix(self) -> None:
        """Allow distinct witnesses and check both directions of the effect."""
        counts = binary_cases()
        self.assertEqual(counts.total(), 107800)
        self.assertEqual(counts[(False, True, True)], 930)
        self.assertEqual(counts[(True, True, False)], 190)
        self.assertEqual(counts[(False, True, False)], 100)

    def test_nested(self) -> None:
        """A direct path can identify a cycle, a stop, or an unresolved state."""
        first = Step(2, 1, 1, 1)
        self.assertEqual(fate((1,), (first,)), "unresolved")
        self.assertEqual(fate((1,), (first, Step(1, 1, 1, 1))), "cycle_2")
        self.assertEqual(fate((1,), (first, Step(0, 1, 0, 0))), "end")
        self.assertEqual(fate((1,), (first, Step(MISSING, 0, 0, 0))), "silent")

    def test_enlargement(self) -> None:
        """Supplying a new occurrence can lengthen the opening itself."""
        counts = small()
        self.assertEqual(counts["enlargements"], 908)
        self.assertEqual(counts["blocked"], 72)
        self.assertEqual(counts["extra"], 28)
        # In aa, aba the top stays at two, so width three is impossible.
        # Adding abba also licenses displacement three and lets aaaa fit.
        self.assertGreater(least(tuple("aaa"), ("a",), 2, 2), 2)
        self.assertEqual(least(tuple("aaa"), ("a",), 2, 3), 3)

    def test_pairs(self) -> None:
        """Absolute pair counts agree while every third letter changes."""
        first = ["aaa", "abb", "bab", "bba"]
        second = ["aab", "aba", "baa", "bbb"]

        def pairs(rows: list[str]) -> Counter[tuple[int, int, str, str]]:
            return Counter(
                (i, j, a, b)
                for s in rows
                for i, a in enumerate("^" + s + "$")
                for j, b in enumerate("^" + s + "$")
            )

        self.assertEqual(pairs(first), pairs(second))
        for a, b in zip(first, second, strict=True):
            self.assertEqual(a[:2], b[:2])
            self.assertNotEqual(a[-1], b[-1])
