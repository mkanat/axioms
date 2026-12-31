"""Exercise the independent placement checks on controlled observations."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from array import array
from itertools import product
from typing import TYPE_CHECKING

from .contrast import comparisons, select
from .election import active, elect
from .positions import Point, changes, selections
from .sites import Evidence, Opening, Source, through_end, varied

if TYPE_CHECKING:
    from .sites import Words

X = 100
Y = 50
Z = 40
BETWEEN = (1, 2, 3, 4, 5)


def source(p: int, y: int, tail: Words, *, page: int = 1, d: int = 2) -> Source:
    """Give each site a single designated return and a short continuation."""
    return Source(p, d, X, y, page, (y, *tail, *((0,) * (17 - len(tail)))))


def opening(sites: list[Source], *, second: int = 9) -> Evidence:
    """Choose a fixed response to keep each test independent of the initial vote."""
    q = (1, second, 9, X, 10)
    proposal = tuple(X if w < 0 else w for w in sites[0].marked)
    return Evidence(
        Opening(8, 0, 10, q), len(q), sites, sites[0], proposal, 1, known=True
    )


class Ballots(unittest.TestCase):
    """Separate literal X, repeated address, End and missing votes."""

    def test_address(self) -> None:
        """Literal X cannot support a different address voting for the same Mass."""
        rows = [
            source(11, Y, (Y, 31)),
            source(12, Z, (Z, 31), page=2),
            source(13, 33, (X, 32)),
            source(14, 34, (X, 32)),
        ]
        result = elect(rows, "supported", 1)
        self.assertEqual(
            (result.words[:2], result.marks, result.surviving), ((X, 31), 1, 2)
        )
        repeated = elect([*rows, source(15, 35, (X, 32))], "supported", 1)
        self.assertEqual(
            (repeated.words[:2], repeated.marks, repeated.surviving), ((X, 32), 0, 3)
        )

    def test_pages(self) -> None:
        """Every subset must have a genuine pair differing on both attributes."""
        choices = ((1, Y), (1, Z), (2, Y), (2, Z))
        for assignments in product(choices, repeat=4):
            rows = [
                source(i + 1, y, (y,), page=p) for i, (p, y) in enumerate(assignments)
            ]
            varied_pair = any(
                a != b and x != y for a, x in assignments for b, y in assignments
            )
            self.assertEqual(varied(rows) == 3, varied_pair)
            self.assertEqual(bool(elect(rows, "supported", 1).marks), varied_pair)

    def test_unsupported(self) -> None:
        """An earlier supported return does not confirm the one after a disagreement."""
        rows = [source(2, Y, (Y, 7, Y)), source(3, Z, (Z, 8, Z), page=2)]
        self.assertEqual(elect(rows, "supported", 1).words[:3], (X, 7, Y))
        self.assertEqual(elect(rows, "always", 1).words[:3], (X, 7, X))
        self.assertEqual(elect(rows, "designated", 1).words[:3], (Y, 7, Y))

    def test_end(self) -> None:
        """A winning End terminates the choice even beside a longer continuation."""
        rows = [source(2, Y, ()), source(3, Z, (18, 19), page=2)]
        result = elect(rows, "always", 1)
        self.assertEqual(
            (result.initial, result.surviving, result.words), (2, 1, (0,) * 12)
        )
        self.assertNotEqual(elect([], "always", 1), result)
        text = memoryview(array("I", (0, 0, 8, 0, 9, 0)))
        self.assertEqual(through_end(text, 2, 4), (8, 0, 0, 0))

    def test_other_address(self) -> None:
        """An extra fixed X need not be the earlier proposed source."""
        a, b = source(2, Y, ()), source(3, Z, (), page=2, d=4)
        e = opening([a, b], second=X)
        tags = active(e)
        self.assertEqual(tags.fixed_x, 1)
        self.assertEqual(tags.groups["incidental"], [a])
        self.assertEqual(tags.groups["other"], [b])
        self.assertFalse(tags.groups["strict"])

    def test_incidental_y(self) -> None:
        """One donor can have another fixed Y while a second donor has none."""
        a, b = source(2, Y, ()), source(3, Z, (), page=2)
        e = opening([a, b], second=Y)
        tags = active(e)
        self.assertEqual((tags.fixed_x, tags.fixed_y), (0, 1))
        self.assertEqual(tags.groups["incidental"], [a])
        self.assertEqual(tags.groups["strict"], [b])
        self.assertEqual(tags.groups["exact"], [a, b])


class Alternatives(unittest.TestCase):
    """Require an eligible comparison before interpreting a repetition."""

    def test_article_support(self) -> None:
        """Two placements may belong to one article, which can support both roles."""
        rows = [
            source(2, Y, (*BETWEEN, Y)),
            source(3, Z, (*BETWEEN, Z), page=2),
            source(4, Z, (*BETWEEN, Z), page=2),
            source(5, Z, (*BETWEEN, Y), page=2),
            source(6, Z, (*BETWEEN, Z), page=1),
            source(7, Y, (*BETWEEN, Y), page=3),
        ]
        claim = next(comparisons(opening(rows), rows))
        self.assertEqual((claim.others, claim.moves, claim.stays), (1, 1, 1))
        self.assertEqual((claim.category(1), claim.category(2)), ("both", "neither"))

    def test_intervening_returns(self) -> None:
        """Earlier returns may agree by address while their spellings differ."""
        rows = [
            source(2, Y, (Y, 2, 3, 4, 5, Y)),
            source(3, Z, (Z, 2, 3, 4, 5, Z), page=2),
        ]
        raw, marked, *_ = comparisons(opening(rows), rows)
        self.assertEqual(raw.category(1), "no_witness")
        self.assertEqual(marked.category(1), "moves")
        self.assertEqual(raw.earlier, "100 50 2 3 4 5")
        self.assertEqual(marked.earlier, "100 100 2 3 4 5")

    def test_intervals(self) -> None:
        """First six, later starts and the twelfth new position have exact boundaries."""
        a = source(10, Y, (1, 2, 3, 4, Y, Y))
        self.assertEqual(select([a], 1, outside=False), (5, a))
        self.assertEqual(select([a], 1, outside=True), (6, a))
        b = source(12, Z, (9,) * 16 + (Z,))
        self.assertEqual(select([b], 6, outside=True), (17, b))
        self.assertIsNone(select([b], 5, outside=True))

    def test_separate_positions(self) -> None:
        """Changing the earlier address can change the same physical target's answer."""
        first = Point("trial", 1, 4, 6, 1, 20, 10, 29, X, Y, Z, ())
        last = first._replace(request=2, u=4, v=13, x=Z)
        elsewhere = first._replace(request=3, u=5, p=24, target=X)
        items = [first, last, elsewhere]
        filtered = dict(selections(items))
        self.assertEqual(filtered["first_p"], [first, elsewhere])
        self.assertEqual(filtered["last_p"], [last, elsewhere])
        self.assertEqual(filtered["first_up"], items)
        self.assertEqual(filtered["first_q"], [first])
        self.assertEqual(filtered["first_vq"], [first, last])
        self.assertEqual(changes(items), [1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0])
