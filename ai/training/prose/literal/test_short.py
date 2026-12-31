# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the direct string counter and ordered comparisons used in the audit."""

from __future__ import annotations

import tempfile
import unittest
from array import array
from collections import Counter
from pathlib import Path

from ai.training.prose.literal.check_short import Leaders, frequencies


class ShortAudit(unittest.TestCase):
    """Prefix counts include overlaps, exact End positions and filter collisions."""

    def test_patterns(self) -> None:
        """Compare with direct integer slices, including absent strings."""
        high = 2**22 + 1
        text = (0, 0, 1, 1, 1, 1, 0, high, 1, 1, 0, high, 1, 0, 1, high, 1, 0)
        asked = {
            text[i : i + n]
            for n in range(2, 7)
            for i in range(len(text) - n + 1)
            if 0 not in text[i : i + n - 1]
        }
        asked.update({(high, high), (1, 1, high), (1, 1, 1, 1, 1)})
        counts: dict[tuple[int, ...], int] = {
            key: sum(text[i : i + len(key)] == key for i in range(len(text)))
            for key in asked
        }
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "text"
            source.write_bytes(array("I", text).tobytes())
            self.assertEqual(frequencies(source, asked, folder), counts)

    def test_release(self) -> None:
        """The first shorter difference wins even when the broadest count reverses."""
        tie = Leaders(
            (1, 2, 3, 4),
            1,
            {(5, 0): 27, (6, 0): 29},
            Counter({5: 3, 6: 1}),
        )
        counts: dict[tuple[int, ...], int] = {
            (*tie.ending[i:], word, 0): votes
            for word, profile in ((5, (1, 2, 2, 4)), (6, (1, 2, 3, 3)))
            for i, votes in enumerate(profile)
        }
        self.assertEqual(set(counts), tie.patterns())
        self.assertEqual(tie.resolve(counts), (29, 27, (4, 2, 1, 2, 2, 3, 4, 3)))
        counts[(1, 2, 3, 4, 5, 0)] += 1
        with self.assertRaisesRegex(ValueError, "support"):
            tie.resolve(counts)
