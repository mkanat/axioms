"""Check inversion, sharp collisions, and direct versus packed enumeration."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, product
from typing import TYPE_CHECKING
from unittest import TestCase

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

from ai.training.allpairs.equivalence.run import (
    binary,
    decode_bag,
    decode_counts,
    decode_triples,
    distinct,
    intervals,
    pairs,
    shifted,
    triples,
    witnesses,
)


def patterns(rows: list[str], order: int) -> Counter[tuple[str, tuple[int, ...]]]:
    """Count signed patterns directly with the first slot as origin."""
    return Counter(
        (
            "".join(row[i] for i in positions),
            tuple(i - positions[0] for i in positions),
        )
        for row in rows
        for positions in product(range(len(row)), repeat=order)
    )


class TestViews(TestCase):
    """Each character is a Mass."""

    def test_single_rows(self) -> None:
        """Check three inverses for each nonempty binary row through length eight."""
        for length in range(1, 9):
            for row in binary(length):
                self.assertEqual(decode_counts(pairs([row])), row)
                self.assertEqual(decode_triples(triples([row]).keys()), row)
                marked = pairs(["^" + row])
                self.assertEqual(
                    "".join(
                        a
                        for _, a in sorted(
                            (d, a) for a, b, d in marked if b == "^" and d
                        )
                    ),
                    row,
                )

    def test_support_collision(self) -> None:
        """Find a collision and rule it out for shorter binary rows."""
        first = pairs(["aababbaa"])
        second = pairs(["aabbabaa"])
        self.assertEqual(first.keys(), second.keys())
        self.assertNotEqual(first, second)
        for n in range(1, 8):
            self.assertEqual(len({frozenset(pairs([row])) for row in binary(n)}), 2**n)

    def test_repeated_occurrences(self) -> None:
        """Pairwise counts can pass even when the proposed triple is absent."""
        row = "aabaa"
        self.assertLessEqual(pairs(["aaa"]), pairs([row]))
        self.assertNotIn("aaa", row)
        self.assertNotIn(("a", "a", "a", 1, 2), triples([row]))

    def test_pairs_as_rows(self) -> None:
        """Recover original rows and pair counts even with duplicate rows."""
        rows = ["aba", "a", "aba"]
        restored = {}
        projected = Counter()
        for a, b, r, j, d, row in witnesses(rows):
            restored[r] = row
            projected[(a, b, d)] += 1
            self.assertEqual((row[j + d], row[j]), (a, b))
        self.assertEqual(restored, dict(enumerate(rows)))
        extracted = Counter(
            (a, b, v - u)
            for (a, b, _, u, v), count in triples(rows).items()
            if v == 0
            for _ in range(count)
        )
        self.assertEqual(extracted, projected)

    def test_sharp_examples(self) -> None:
        """Adding fixed boundary markers preserves the count equalities."""
        for k in range(2, 5):
            left = shifted(k, 0)
            right = shifted(k, 1)
            self.assertEqual(len(left), 2 ** (k - 1))
            self.assertEqual(len(left), len(right))
            self.assertTrue(set(left).isdisjoint(right))
            for rows in (left, right):
                rows[:] = ["^" + row + "$" for row in rows]
            self.assertEqual(patterns(left, k), patterns(right, k))
            self.assertNotEqual(patterns(left, k + 1), patterns(right, k + 1))
            self.assertEqual(pairs(left), pairs(right))
            if k >= 3:
                self.assertEqual(triples(left), triples(right))
            else:
                self.assertNotEqual(triples(left), triples(right))

    def test_all_depths(self) -> None:
        """Recover mixed lengths, overlaps, and repeated rows by subtraction."""
        rows = [row for n in range(1, 4) for row in binary(n)]
        for bag in combinations_with_replacement(rows, 3):
            self.assertEqual(decode_bag(intervals(bag)), Counter(bag))
        self.assertEqual(intervals(["aba"]).keys(), intervals(["aba", "ba"]).keys())

    def test_packed(self) -> None:
        """Check packed signatures against ordinary Counters."""
        self.check_projection(pairs)
        self.check_projection(triples)

    def check_projection[K](
        self, project: Callable[[Iterable[str]], Counter[K]]
    ) -> None:
        """Compare direct and packed signatures of one projection."""
        rows = binary(3)
        for size in (2, 4):
            bags = list(combinations_with_replacement(rows, size))
            columns = [project([row]) for row in rows]
            self.assertEqual(
                distinct(columns, size, support=False),
                len({frozenset(project(bag).items()) for bag in bags}),
            )
            self.assertEqual(
                distinct(columns, size, support=True),
                len({frozenset(project(bag)) for bag in bags}),
            )
