# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check independent reordering, packed metrics, exact End and article signs."""

from __future__ import annotations

import unittest

from ai.training.prose.returns.checks.details import (
    Cut,
    Group,
    controls,
    packet,
    verify_broad,
)
from ai.training.prose.returns.checks.direct import Outcome, Pair

X = (4, 7, 8, 10, 12, 14, 16)
P = Pair(6, 445, 1, 413, 1, 2, 2, 2, 1, 0)
A = (1, 2, 3, 4, 5, 6)
B = (1, 2, 3, 4, 5, 7)


class Controls(unittest.TestCase):
    """Test both possible shifts of the real neighbor of X."""

    def test_before(self) -> None:
        """The preceding word can become the token after X."""
        r = controls(P, X, (9, 1, 2, 3, 4, 5, 6))
        self.assertEqual(r[0], (9, 7, 8, 3, 4, 5))
        self.assertEqual(r[1], (9, 1, 2, 3, 4, 5))
        self.assertEqual(r[2], (9, 8, 10, 3, 4, 5))
        self.assertEqual(r[3], (9, 4, 7, 3, 4, 5))
        self.assertEqual(r[4], (7, 8, 9, 3, 4, 5))

    def test_clipped(self) -> None:
        """The real neighbor can move beyond the boundary of the reply."""
        r = controls(P._replace(h=5), X, (1, 2, 3, 4, 5, 6, 7))
        self.assertEqual(r[0], (1, 2, 3, 4, 5, 7))
        self.assertEqual(r[-1], (1, 2, 3, 4, 7, 8))

    def test_after(self) -> None:
        """Require a real token after an immediate exchange to move X right."""
        p = P._replace(h=0)
        self.assertEqual(controls(p, X, (1, 2, 3))[-1], (3, 7, 8, 0, 0, 0))
        self.assertEqual(controls(p, X, (1, 2))[-1], ())
        with self.assertRaisesRegex(ValueError, "Misplaced transfer"):
            controls(p, X, (1,))


def fixture() -> Cut:
    """Make a six-word gain over the first three alternatives."""
    return Cut(
        Outcome(P, 3, 2, 1, B, A, A),
        0,
        0,
        2,
        9,
        6,
        B,
        clear=True,
        new=True,
        first_page=True,
        first_return=True,
    )


class PackedCounts(unittest.TestCase):
    """Compare complete packed totals and the individual fields by hand."""

    def test_page_signs(self) -> None:
        """Offset opposing answers on one page without offsetting across pages."""
        r = fixture()
        group = Group()
        for row, (page, truth) in enumerate(((0, B), (0, A), (1, A), (2, B), (2, B))):
            c = r._replace(row=row, page=page, truth=truth)
            group.add(c, packet(c, (A, A, A, B)))
        group.finish()
        self.assertEqual(
            group.report("one"), (3, 5, 5, 5, 5, 5, 5, 5, 2, 2, 5, 3, 2, 1, 1)
        )
        self.assertEqual(
            group.report("chosen"), (3, 5, 5, 5, 5, 5, 5, 5, 3, 3, 0, 0, 0, 0, 0)
        )
        report = (
            3,
            5,
            5,
            5,
            5,
            5,
            5,
            5,
            5,
            2,
            2,
            5,
            5,
            5,
            3,
            3,
            0,
            0,
            0,
            5,
            3,
            2,
            1,
            1,
        )
        verify_broad("issued", report, group)
        with self.assertRaisesRegex(ValueError, "Different broad comparison"):
            verify_broad("issued", (*report[:-1], 2), group)

    def test_end(self) -> None:
        """A correct immediate End counts once and for full reply, never for six."""
        r = fixture()
        zero = (0,) * 6
        c = r._replace(n=0, truth=zero, result=r.result._replace(chosen=zero))
        group = Group()
        group.add(c, packet(c, (A, A, A, zero)))
        group.finish()
        self.assertEqual(
            group.report("chosen"), (1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0)
        )
        with self.assertRaisesRegex(ValueError, "Different exchange"):
            packet(c, (A, A, A, B))
