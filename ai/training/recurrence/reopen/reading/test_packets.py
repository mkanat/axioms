# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise anonymous assignments and replay without reading a corpus page."""

from __future__ import annotations

import unittest

from ai.training.recurrence.reading.deal import Display
from ai.training.recurrence.reopen.reading.packets import Sample, deal, enough, replay
from ai.training.recurrence.reopen.reading.score import sensitivity


class Packets(unittest.TestCase):
    """Keep duplicates together and alternatives apart."""

    def test_replay(self) -> None:
        """Check one display per opening per reader and reject an altered vote."""
        a, b, c = (Display("one", s) for s in ("two", "nine", "other"))
        rows = [
            Sample("broad", long=False, displays=(a, a, b, None)),
            Sample("changed", long=True, displays=(a, b, c, c)),
        ]
        packs = deal(rows)
        self.assertEqual(sum(map(len, packs.values())), 6)
        self.assertEqual(max(map(len, packs.values())), 1)
        data = "".join(
            f"{code}\t001\t{d.key()}\tA\n"
            for code, items in packs.items()
            for d in items
        )
        grades = replay(rows, data)
        self.assertEqual(len(grades), 3)
        self.assertTrue(all(v.accepts() for v in grades.values()))
        with self.assertRaises(ValueError):
            replay(rows, data.replace("\tA\n", "\tZ\n", 1))
        with self.assertRaises(ValueError):
            replay(rows, data.replace(a.key(), b.key(), 1))

    def test_twelve(self) -> None:
        """Require twelve real positions before an End."""
        self.assertTrue(enough((1,) * 12))
        self.assertFalse(enough((*range(1, 12), 0)))

    def test_omission(self) -> None:
        """Drop all pages touched by a single session simultaneously."""
        self.assertEqual(
            sensitivity([1, 1, -1], [{"u01"}, {"u01"}, {"v04"}]), (-100, 100)
        )
