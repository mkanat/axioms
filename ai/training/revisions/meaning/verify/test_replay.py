# ruff: file-ignore[pytest-unittest-assertion]
"""Check decisions on small constructed observations with known direction and ties."""

from __future__ import annotations

from io import BytesIO
from struct import pack
from unittest import TestCase

from ai.training.revisions.meaning.verify.replay import (
    EDIT,
    HEADER,
    PATHWAY,
    SAMPLE,
    Event,
    Partners,
    Route,
    Run,
    Visit,
    match,
    ordinary,
    partners,
    write,
)

FRAME = (1, 2, 3, 4)


def absent(_: int) -> Visit:
    """Supply a spelling with no other observed use."""
    return Visit(0, ({}, {}, {}, {}))


def reply(pool: Partners) -> dict[str, int]:
    """Read all decisions by their declared field names."""
    return dict(zip(HEADER.split()[1:], write(FRAME, pool, absent), strict=True))


class WriterTest(TestCase):
    """Exercise directional and page accounting before comparing real forecasts."""

    def test_direct(self) -> None:
        """Choose the earlier line among witnesses allowed in each direction."""
        edits = bytearray()
        for page, old, new, line in [
            (10, 7, 2, 9),
            (11, 7, 3, 8),
            (11, 2, 7, 3),
            (10, 3, 7, 5),
        ]:
            edits.extend(EDIT.pack(page, old, new, *FRAME, 1, line))
        out = reply(partners(7, edits, bytearray()))
        for key in ("forward", "backward", "both", "weaker", "aligned", "together"):
            self.assertEqual(out[key], 0)
        for key in ("common", "ranked", "wrong", "near", "all_plain", "all_columns"):
            self.assertEqual(out[key], 2)
        for key in ("forward_first", "aligned_first"):
            self.assertEqual(out[key], 3)

    def test_reverse_only(self) -> None:
        """Permit the reverse partner only in comparisons which admit it."""
        reversed_rows = [
            Event(4, forward=False, sides=FRAME, line=2),
            Event(5, forward=False, sides=FRAME, line=3),
        ]
        newer = [Event(6, forward=True, sides=FRAME[::-1], line=4)]
        out = reply(Partners({2: reversed_rows, 3: newer}, {}))
        self.assertEqual((out["ranked"], out["backward"], out["weaker"]), (2, 2, 0))
        self.assertEqual((out["forward"], out["aligned"], out["retry"]), (3, 3, 3))

    def test_first(self) -> None:
        """Tie-break on the earliest permitted event even when it matched less."""
        a = [
            Event(10, forward=True, sides=FRAME[::-1], line=1),
            Event(11, forward=True, sides=FRAME, line=4),
        ]
        b = [
            Event(12, forward=True, sides=FRAME, line=2),
            Event(13, forward=True, sides=FRAME[::-1], line=3),
        ]
        out = reply(Partners({3: b, 2: a}, {}))
        self.assertEqual((out["aligned"], out["together"]), (0, 0))
        self.assertEqual((out["ranked"], out["aligned_first"]), (2, 2))

    def test_witnesses(self) -> None:
        """Deduplicate pages, count partners once and prefer separate witnesses."""
        a = [
            Event(10, forward=True, sides=FRAME, line=2),
            Event(11, forward=True, sides=FRAME[::-1], line=3),
            Event(10, forward=True, sides=FRAME, line=4),
        ]
        b = [
            Event(12, forward=True, sides=FRAME, line=7),
            Event(13, forward=True, sides=FRAME, line=8),
        ]
        out = reply(Partners({2: a, 3: b}, {}))
        self.assertEqual((out["same"], out["adjacent"], out["observed"]), (2, 2, 2))
        self.assertEqual((out["common"], out["aligned"], out["ranked"]), (2, 3, 3))
        self.assertEqual((out["mirror"], out["plain"]), (2, 0))

    def test_mutual(self) -> None:
        """Require separate pages for reciprocal support."""
        rows = [
            Event(10, forward=False, sides=FRAME, line=1),
            Event(10, forward=True, sides=FRAME, line=2),
        ]
        self.assertEqual(reply(Partners({3: rows}, {}))["weaker"], 0)
        rows.append(Event(11, forward=False, sides=FRAME, line=3))
        self.assertEqual(reply(Partners({3: rows}, {}))["weaker"], 3)

    def test_mass(self) -> None:
        """Ignore zeros and pair repeated tokens at most once per occurrence."""
        row = Event(11, forward=False, sides=(3, 2, 4, 0), line=2)
        self.assertEqual(match((0, 2, 2, 3), row).counts, (1, 1, 2, 2))
        self.assertEqual(match((0, 0, 0, 0), row).counts, (0, 0, 0, 0))

    def test_sample(self) -> None:
        """Separate columns across rows from matches on one page."""
        rows = [
            SAMPLE.pack(75, 1, 2, 9, 9),
            SAMPLE.pack(86, 9, 9, 3, 4),
            SAMPLE.pack(99, 1, 2, 3, 9),
        ]
        bounds = BytesIO(pack("<8I", 0, 0, 0, 2, 2, 1, 3, 0))
        lookup = ordinary(bounds, BytesIO(b"".join(rows)))
        self.assertEqual(lookup(1).match(FRAME), (2, 4))
        self.assertEqual(lookup(2).match(FRAME), (3, 3))
        out = write(FRAME, Partners({}, {1: Route(2, 4, 1), 2: Route(2, 4, 1)}), lookup)
        result = dict(zip(HEADER.split()[1:], out, strict=True))
        self.assertEqual(
            (result["joint"], result["union_cells"], result["prevalent"]), (2, 1, 1)
        )

    def test_chain(self) -> None:
        """Read a directed chain relative to the requested endpoint."""
        paths = bytearray(PATHWAY.pack(2, 7, 1, 2, 3, 2, 0, 0, 0, 0, 0, 8))
        paths.extend(PATHWAY.pack(7, 9, 1, 2, 5, 1, 0, 0, 0, 0, 0, 8))
        out = reply(partners(7, bytearray(), paths))
        self.assertEqual((out["chain"], out["strength"]), (9, 9))
        for key in ("bridge", "joint", "swapped", "retry", "prevalent"):
            self.assertEqual(out[key], 0)
        for key in ("bridge_first", "joint_first", "swapped_first"):
            self.assertEqual(out[key], 2)

    def test_retry(self) -> None:
        """Allow a unique two-intermediary fallback only when aligned abstains."""
        one = {5: Route(1, 3, 1)}
        two = {5: Route(2, 3, 0)}
        self.assertEqual(reply(Partners({}, one))["retry"], 0)
        direct = {2: [Event(1, forward=True, sides=FRAME, line=1)]}
        self.assertEqual(reply(Partners(direct, two))["retry"], 2)
        direct[3] = [Event(2, forward=True, sides=FRAME, line=2)]
        self.assertEqual(reply(Partners(direct, two))["retry"], 5)

    def test_empty(self) -> None:
        """Preserve all fields on unknown X and use zero-based request numbers."""
        self.assertFalse(any(reply(Partners({}, {})).values()))
        self.assertEqual(Run("pilot", 3).select(8), {2, 6, 7})
        self.assertEqual(Run("pilot", 0).select(8), set(range(8)))
