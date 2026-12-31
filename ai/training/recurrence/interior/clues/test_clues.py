"""Keep the first disputed Mass distinct from all positions in a transferred X."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import unittest
from array import array
from itertools import product
from typing import TYPE_CHECKING

from ai.training.recurrence.interior.clues.audit import agreement
from ai.training.recurrence.interior.clues.elect import (
    RULES,
    Candidate,
    Contest,
    first_difference,
    frequencies,
    matches,
    winners,
)
from ai.training.recurrence.interior.clues.write import META

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq

FREQ = array("I", [630000, 500000, 630000, 210, 100, 2, 1])


def sample(inner: Seq) -> Contest:
    """Make the first three positions agree and dispute only the fourth."""
    choices = [
        Candidate(
            (2, 3, 4, 5, 1, 1), (0,), (1, 1, 3), (2, 2, 2, 1, 1), (1, 1, 1, 1, 0)
        ),
        Candidate(
            (2, 3, 4, 6, 1, 2), (1,), (1, 2, 3), (2, 2, 2, 1, 1), (2, 1, 1, 1, -1)
        ),
    ]
    return Contest(inner, (1, 2, 3), 3, choices)


class Tests(unittest.TestCase):
    """Check shifted, literal and frequency controls independently."""

    def test_visible_edit(self) -> None:
        """Holding all sites fixed, replacing the cue reverses only that choice."""
        a = winners(sample((5, 1)), FREQ)
        b = winners(sample((6, 1)), FREQ)
        self.assertEqual(a["tie"], b["tie"])
        self.assertEqual((a["cue"].answer[3], b["cue"].answer[3]), (5, 6))
        self.assertEqual(a["frequent"], b["frequent"])
        self.assertEqual(a["after"], b["after"])
        self.assertEqual(a["column_first"].answer[3], 5)

    def test_absent_and_both(self) -> None:
        """When both or neither are present, recover the previous decision."""
        for x in ((4, 3), (6, 5), (5, 5, 6)):
            v = winners(sample(x), FREQ)
            self.assertEqual(v["cue"], v["tie"])

    def test_markers_and_end(self) -> None:
        """Refuse to turn a symbol for an earlier occurrence into a literal clue."""
        for i in (0, -1):
            t = sample((1, 2, 3))
            t.rows[0] = t.rows[0]._replace(answer=(2, 3, 4, i))
            self.assertEqual(first_difference([c.answer for c in t.rows]), 3)
            self.assertFalse(t.active)

    def test_overlays(self) -> None:
        """Reverse all placements of the shared spelling and recheck every origin."""
        words = [s for n in range(1, 5) for s in product((1, 2), repeat=n)]
        for x, y in product(words, repeat=2):
            for h in range(len(y)):
                self.assertEqual(matches(x, y, h), agreement(x, y, h))
                self.assertEqual(
                    matches(x, y, h), matches(x[::-1], y[::-1], len(y) - 1 - h)
                )

    def test_popularity(self) -> None:
        """Rank by complete observed positions even outside a particular frame."""
        f = frequencies(memoryview(array("I", [0, 0, 3, 80, 82, 84, 144, 157])))
        self.assertEqual(tuple(f), (77, 3, 77, 2, 2, 60, 13))
        self.assertEqual(winners(sample((6,)), f)["frequent"].answer[3], 5)
        self.assertEqual(winners(sample((6,)), f)["top"].answer[3], 6)

    def test_fields(self) -> None:
        """Use unique names for saved evidence and candidate continuations."""
        names = (*META, "sites", *RULES)
        self.assertEqual(len(set(names)), len(names))
