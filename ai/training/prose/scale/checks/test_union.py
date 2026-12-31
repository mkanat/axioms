# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the pooling implications with no downloaded files."""

from __future__ import annotations

import unittest
from collections import Counter
from functools import lru_cache
from io import StringIO
from itertools import product
from typing import TYPE_CHECKING

from ai.training.prose.scale.checks.compare import Contrast, Pooled, targets, voted
from ai.training.prose.scale.checks.records import Ballot, Support, answer
from ai.training.prose.scale.checks.union import check

if TYPE_CHECKING:
    from ai.training.prose.scale.checks.records import Words


@lru_cache(maxsize=2048)
def elect(rows: tuple[Words, ...]) -> Ballot:
    """Give every tiny article one site and every tie to the earliest surviving row."""
    complete = Counter(rows)
    whole, votes = complete.most_common(1)[0]
    flags = int(sum(n == votes for n in complete.values()) > 1)
    live = rows
    first = 0
    for i in range(6):
        step = Counter(row[i] for row in live)
        word, n = step.most_common(1)[0]
        if not i:
            first = n
        if sum(x == n for x in step.values()) > 1:
            flags |= 2 if i else 6
        live = tuple(row for row in live if row[i] == word)
        if not word:
            break
    return Ballot(
        Support(1, len(rows), len(rows), votes, first, flags),
        {"one": whole, "one_col": live[0]},
    )


class Pool(unittest.TestCase):
    """Check both forced agreement and genuine counterexamples to stronger claims."""

    def test_every_order(self) -> None:
        """All five-row tables on four replies and ordered, nonempty two-part splits."""
        vocabulary = ((0,), (1, 0), (2, 3, 0), (2, 4, 0))
        count = 0
        for rows in product(vocabulary, repeat=5):
            whole = elect(rows)
            for sides in range(1, 31):
                a = tuple(w for i, w in enumerate(rows) if sides & (1 << i))
                b = tuple(w for i, w in enumerate(rows) if not sides & (1 << i))
                proof = check(elect(a), elect(b), whole)
                count += 1
                if proof.novel_whole:
                    self.assertIn(whole.issued["one"], a)
                    self.assertIn(whole.issued["one"], b)
                if proof.third:
                    head = whole.issued["one_col"][: proof.split + 1]
                    self.assertTrue(any(row[: len(head)] == head for row in a))
                    self.assertTrue(any(row[: len(head)] == head for row in b))
        self.assertEqual(count, 30720)

    def test_shared_stops(self) -> None:
        """A shared first step can lead to a later third choice, including End."""
        a = ((1, 2, 0),) * 3 + ((1, 0),) * 2
        b = ((1, 3, 0),) * 3 + ((1, 0),) * 2
        proof = check(elect(a), elect(b), elect(a + b))
        self.assertTrue(proof.third)
        self.assertEqual(proof.split, 1)
        self.assertTrue(proof.novel_whole)
        self.assertEqual(elect(a + b).issued["one_col"], (1, 0))

    def test_distinct_path(self) -> None:
        """A complete new column winner can belong solely to B, without ties."""
        a = ((1, 2, 0),) * 2 + ((1, 3, 0),)
        b = ((4, 5, 0),) * 4 + ((1, 6, 0),) * 3
        u = elect(a + b)
        proof = check(elect(a), elect(b), u)
        self.assertTrue(proof.novel_column)
        self.assertFalse(proof.third)
        self.assertEqual(u.issued["one_col"], (1, 6, 0))
        self.assertNotIn(u.issued["one_col"], a)
        self.assertEqual(u.record.flags, 0)

    def test_wrong_pool(self) -> None:
        """Reject a lost voter and a drift after a common first position."""
        a = elect(((1, 2, 0),))
        b = elect(((1, 2, 0),) * 2)
        with self.assertRaises(ValueError):
            check(a, b, b)
        joined = elect(((1, 2, 0),) * 3)
        altered = joined._replace(issued={**joined.issued, "one_col": (1, 9, 0)})
        with self.assertRaises(ValueError):
            check(a, b, altered)

    def test_observed_direction(self) -> None:
        """The side with more independent articles may have fewer total sites."""
        a = Support(3, 4, 2, 3, 3, 0)
        b = Support(3, 3, 3, 1, 1, 0)
        conditions = voted(a, b, column=True)
        self.assertIn(("more_pages_fewer_sites", "b"), conditions)
        self.assertIn(("more_votes", "a"), conditions)
        c = b._replace(width=4)
        self.assertIn(("wider_fewer_sites", "b"), voted(a, c, column=False))

    def test_counts(self) -> None:
        """Retain events where all miss and distinguish a changed winner from a gain."""
        pair = Contrast()
        merged = Pooled()
        for a, b, u in product(((0,), (), (2,)), repeat=3):
            pair.add(a, b, (0,))
            merged.add((a, b, u), (0,), 1)
        self.assertEqual(pair.n, 27)
        self.assertEqual(
            (
                pair.same_right,
                pair.same_wrong,
                pair.only_a,
                pair.only_b,
                pair.neither_different,
            ),
            (3, 6, 6, 6, 6),
        )
        self.assertEqual(merged.u_right, 9)
        self.assertEqual(merged.u_new_right, 4)
        self.assertEqual(merged.u_over_wider, 6)
        self.assertEqual(merged.u_lost_both, 2)

    def test_boundary(self) -> None:
        """Do not credit an abstention for a paragraph shorter than six."""
        self.assertEqual(answer(StringIO("0\tabstain\t\n"), 0, 6), ())
        self.assertEqual(answer(StringIO("0\tEnd\t\n"), 0, 6), (0,))
        with self.assertRaises(ValueError):
            answer(StringIO("0\tlimit\t1 2 3\n"), 0, 6)
        self.assertEqual(dict(targets((1,) * 5 + (0,))).keys(), {"next", "through"})
        self.assertEqual(dict(targets((1,) * 6 + (0,)))["six"], (1,) * 6)
