# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Challenge two-position transfers with known winners and deliberate failures."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.training.prose.joint.slot.check.pilot import continuation
from ai.training.prose.joint.slot.check.replay import (
    EMPTY,
    Book,
    Opening,
    Vote,
    decide,
    opening,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.slot.check.replay import Result, Sequence

X, Y, Z, Q, B, F, G, H = range(1, 9)
P = (20, 21, 22)


def fixture(*rows: tuple[int, Sequence], q: Sequence = (Q,)) -> Result:
    """Present P X Q against an initial training row P Y Q Z on article zero."""
    prefix = (*P, X, *q)
    book = Book(((0, (*P, Y, *q, Z)), *rows))
    x = opening(book, prefix, 0, len(prefix), len(prefix) + 1)
    if x is None:
        raise ValueError("Fixture unexpectedly missed the first alignment")
    return decide(book, x)


class TransferTests(TestCase):
    """Check spelling identities, displacement, article constraints and vote counts."""

    def test_lisbon(self) -> None:
        """Read X as Lisbon, Y as Madrid, Q as comma, B as in, Z as Spain."""
        a = fixture((1, (Y, B, Z)), (2, (X, B, F)))
        self.assertEqual(a.query, Opening(0, 5, 2, 6, X, Y, Z))
        self.assertEqual(a.votes["exact"], Vote(1, F, 1, 13))
        self.assertEqual(a.direct, (9, 4))
        self.assertEqual(a.other, (0, 0))
        self.assertEqual(a.votes["distinct"], EMPTY)

    def test_articles(self) -> None:
        """Enumerate all assignments to the donor page and two other pages."""
        for a, b, c in product(range(3), repeat=3):
            rows = (a, (X, B, F)), (b, (Y, B, Z)), (c, (Y, B, Z))
            answer = fixture(*rows)
            ys = [i for i, s in ((13, b), (17, c)) if len({0, a, s}) == 3]
            self.assertEqual(answer.votes["exact"], Vote(1, F, 1, 9) if ys else EMPTY)
            self.assertEqual(answer.direct, (ys[0], 4) if ys else (0, 0))

    def test_collisions(self) -> None:
        """Reject repeated endpoints except for explicitly permitting the original Z."""
        a = fixture(
            (1, (Y, B, Z)),
            (2, (X, B, Z)),
            (2, (X, B, X)),
            (2, (X, B, Y)),
            (3, (X, Q, F)),
            (4, (Y, Q, Z)),
        )
        self.assertEqual(a.votes["every"], EMPTY)
        self.assertEqual(a.votes["exact"], EMPTY)
        self.assertEqual(a.votes["allow"], Vote(1, Z, 1, 13))

    def test_boundary(self) -> None:
        """Never join the end of an X or Y row to the beginning of another."""
        a = fixture(
            (1, (X, B)),
            (1, (F, X, B, G)),
            (2, (Y, B)),
            (2, (Z,)),
            (2, (B, Y)),
        )
        self.assertEqual(a.votes["every"], Vote(1, G, 1, 13))
        for name in ("exact", "shared", "moved", "reversed", "matched"):
            self.assertEqual(a.votes[name], EMPTY)
        b = Book([(1, (X, F)), (2, (Y, G))])
        self.assertEqual(continuation(b, 3), (F, 0, 0, 0, 0, 0))

    def test_direction(self) -> None:
        """Keep B ordered when reversing the endpoints or moving Z one place."""
        a = fixture(
            (1, (X, B, H, F)),
            (2, (Y, B, H, G, Z)),
            (3, (Z, B, H, Y)),
            (4, (Y, H, B, Z)),
            q=(Q, G),
        )
        for name in ("moved", "reversed", "distinct", "shared"):
            self.assertEqual(a.votes[name], Vote(1, F, 1, 10))
        self.assertEqual(a.votes["exact"], EMPTY)
        self.assertEqual(a.votes["matched"], EMPTY)

    def test_evidence(self) -> None:
        """Count independent kinds of support for the same winning F."""
        origins = (1, (X, B, F)), (2, (Y, B, Z, Y, H, Z))
        for page, middle, extra in product((1, 3), (B, H), (False, True)):
            other = (0, (X, Q, F) if extra else (X,))
            a = fixture(*origins, (page, (X, middle, F)), other)
            expected = 4 + (page == 3) + 2 * (middle == H) + 8 * extra
            self.assertEqual(a.direct, (13, expected))
            self.assertEqual(a.votes["exact"], Vote(2, F, 2, 9))

    def test_duplicate_ys(self) -> None:
        """A third party's frequent Y cannot multiply the votes of one X."""
        a = fixture(
            (1, (X, H, G, X, B, F)),
            (2, (Y, H, Z, Y, B, Z)),
            (3, (Y, B, Z) * 10),
        )
        self.assertEqual(a.votes["exact"], Vote(2, G, 1, 9))
        self.assertEqual(a.direct, (16, 4))

    def test_distinct_controls(self) -> None:
        """Keep the same X pool for equal-sized, global and nearest alternatives."""
        a = fixture(
            (1, (X, H, G, X, B, F, X, B, F)),
            (2, (Y, H, X, Y, B, Z)),
            (2, (G,) * 5),
        )
        self.assertEqual(a.votes["exact"], Vote(2, F, 2, 12))
        self.assertEqual(a.votes["shared"], Vote(3, F, 2, 12))
        self.assertEqual(a.votes["distinct"], Vote(1, G, 1, 9))
        self.assertEqual(a.votes["matched"], Vote(2, G, 1, 9))
        self.assertEqual(a.votes["frequency"], Vote(3, G, 1, 9))
        self.assertEqual(a.votes["closest"], Vote(3, F, 2, 12))

    def test_shift(self) -> None:
        """Ask about previous displacements at d even when j supplies the answer."""
        rows = (1, (X, B, G, F)), (2, (Y, B, G, Z))
        for tail, flag in (((X,), 0), ((X, G, F), 4), ((X, Q, F), 12)):
            a = fixture(*rows, (0, tail))
            self.assertEqual(a.other, (14, flag))
            self.assertEqual(a.votes["other"], Vote(1, F, 1, 9))
            self.assertEqual(a.votes["exact"], EMPTY)

    def test_first_alignment(self) -> None:
        """Check both inclusive limits and all invalid donor endpoints."""
        for d in (2, 5, 6):
            prefix = (*P, X, *((Q,) * (d - 1)))
            for x_n, z in product((0, 2048, 2049), (X, Y, Z, 0)):
                donor = (*P, Y, *prefix[4:]) + ((z,) if z else ())
                book = Book([(0, donor), (1, (B, *(X,) * x_n))])
                seen = opening(book, prefix, 0, len(prefix), len(prefix) + 1)
                self.assertEqual(seen is not None, d <= 5 and x_n == 2048 and z == Z)

    def test_multiple_mismatches(self) -> None:
        """Reject an address inconsistent with a single differing position."""
        book = Book([(1, (*P, Y, B, Z))])
        with self.assertRaises(ValueError):
            opening(book, (*P, X, Q), 0, 5, 6)
