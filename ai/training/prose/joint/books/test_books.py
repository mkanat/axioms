# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small checks of equal weighting and direct comparisons between issued replies."""

from __future__ import annotations

import unittest
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.joint.books.opening import Contrast, ledger, source
from ai.training.prose.joint.books.scores import inspect


def work(page: int, n: int, gain: int, loss: int) -> dict[str, str]:
    """Make a row whose only changes are direct paired wins and losses."""
    return {
        "work": str(page),
        "n": str(n),
        "gain": str(gain),
        "loss": str(loss),
        "changed": str(gain + loss),
        "before": str(loss),
        "after": str(gain),
    }


class BookTest(unittest.TestCase):
    """Require both the paired totals and the different denominators."""

    def test_single(self) -> None:
        """The leave-one-out denominator is undefined with one work."""
        row = work(0, 8, 1, 3)
        total = {
            **row,
            "works": "1",
            "up": "0",
            "down": "1",
            "dropped_n": "0",
            "dropped_net": "0",
            "pp": "-25",
            "mean_pp": "-25",
            "sd_pp": "NA",
            "low_pp": "NA",
            "high_pp": "NA",
            "rest_pp": "-25",
        }
        inspect(total, [row])
        with self.assertRaises(ValueError):
            inspect({**total, "low_pp": "0"}, [row])

    def test_equal_contributions(self) -> None:
        """Equal gains omit the earlier work even when it has a different length."""
        pages = [work(0, 2, 1, 0), work(1, 4, 1, 0), work(2, 8, 1, 0), work(3, 8, 2, 0)]
        total = {
            **work(0, 22, 5, 0),
            "works": "4",
            "up": "4",
            "down": "0",
            "dropped_n": "14",
            "dropped_net": "4",
            "pp": str(500 / 22),
            "mean_pp": "28.125",
            "sd_pp": "15.728821739",
            "low_pp": "20",
            "high_pp": str(400 / 14),
            "rest_pp": "12.5",
        }
        inspect(total, pages)
        with self.assertRaises(ValueError):
            inspect({**total, "dropped_n": "18"}, pages)
        with self.assertRaises(ValueError):
            inspect(total, [pages[0], pages[0], *pages[2:]])

    def test_cancel(self) -> None:
        """Two changes on one work can have no net sign."""
        cells = Contrast()
        cells.compare(0, (1,), (0,), (0,))
        cells.compare(0, (1,), (0,), (1,))
        cells.compare(1, (1,), (0,), (0,))
        self.assertEqual(cells.values(), (3, 2, 3, 1, 2, 2, 1, 1, 0))

    def test_end(self) -> None:
        """End is one outcome, and silence is another."""
        words = memoryview(pack("<7I", 0, 0, 1, 2, 3, 0, 9)).cast("I")
        self.assertEqual(source(words, 2, 6), (2, 3, 0, 0, 0, 0))
        self.assertEqual(source(words, 0, 1), (2**32 - 1,))
        self.assertEqual(source(words, 4, 1), (0,))

    def test_ledger(self) -> None:
        """Reject duplicate assignments and allow silence throughout."""
        with TemporaryDirectory() as temp:
            path = Path(temp) / "ledger"
            path.touch()
            self.assertEqual(list(ledger(path, "test")), [])
            path.write_bytes(2 * pack("<7I", 2, 3, 4, 5, 6, 7, 8))
            with self.assertRaises(ValueError):
                list(ledger(path, "test"))
