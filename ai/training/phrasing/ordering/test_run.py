"""Exercise title alignment, transfer and controls using arbitrary symbol names."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import override

from ai.training.completion.index import build
from ai.training.phrasing.ordering.positions import Origin, rotate, shift
from ai.training.phrasing.ordering.run import Reader, best
from ai.training.phrasing.ordering.search import sites, span
from ai.training.subjects.case import write


class TestDirection(unittest.TestCase):
    """Reuse the positions of novel Masses, varying the requested direction."""

    @override
    def setUp(self) -> None:
        """Support two left-neighbor changes using unrelated symbols."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        rows = {
            "Ilya Moon": "Ilya Moon tino va Rubi . Ilya Moon wis frax yel Nara Dale .",
            "Nara Dale": "Nara Dale tino po Rubi . Nara Dale wis flax yel Ilya Moon . Nara Dale frex yel Ilya Moon .",
            "Eli Star": "Eli Star tino va Amber . Eli Star wis frax yel Kiya Dark .",
            "Kiya Dark": "Kiya Dark tino po Amber . Kiya Dark wis flax yel Eli Star . Kiya Dark frex yel Eli Star .",
            "Sana Roe": "Sana Roe tino va Cedar po Birch .",
            "Oli Ice": "Oli Ice tino po Cedar .",
            "Uma Lee": "Uma Lee tino va Birch .",
            "Other": "wis yel . " * 5_000,
        }
        source = folder / "train.txt"
        source.write_text("\n".join(rows.values()) + "\n", encoding="utf-8")
        (folder / "train.titles").write_text("\n".join(rows) + "\n", encoding="utf-8")
        build(source, folder / "index")
        write(folder)
        self.reader = Reader(folder)

    def test_unseen_pairs(self) -> None:
        """Both new names can be generated without being mentioned together."""
        reader = self.reader
        forward = reader.answer("Sana Roe wis frax tino yel")
        reverse = reader.answer("Sana Roe wis flax tino yel")
        other = reader.answer("Wis frex yel Sana Roe wis tino wis")
        self.assertEqual(best(forward.ranks["ordered"]), "oli ice")
        self.assertEqual(best(reverse.ranks["ordered"]), "uma lee")
        self.assertEqual(best(other.ranks["ordered"]), "oli ice")
        self.assertEqual(forward.ranks["ordered"], reverse.ranks["reflected"])
        self.assertEqual(forward.ranks["either"], reverse.ranks["either"])
        self.assertFalse(forward.ranks["old"])
        self.assertEqual(reader.answer("Sana Roe wis frax tino yel"), forward)
        self.assertFalse(reader.answer("unknown").ranks["ordered"])

    def test_pairs(self) -> None:
        """Repeating a pair never creates new shared Masses."""
        t = self.reader.book.table
        pairs = [(0, 1), (2, 3)]
        actual = shift(t, pairs)
        self.assertEqual(actual, shift(t, pairs + pairs))
        self.assertEqual((t.words[actual.first], t.words[actual.second]), ("va", "po"))
        self.assertEqual((actual.direct, actual.reverse), (2, 0))
        self.assertEqual(rotate(pairs), [(0, 3), (2, 1)])
        self.assertLess(shift(t, rotate(pairs)).direct, actual.direct)

    def test_interval(self) -> None:
        """An intervening origin leaves the insertion observable."""
        t = self.reader.book.table
        a, b = t.encode(["va", "po"])
        places = list(sites(t, tuple(t.encode(["va", "Cedar", "po", "Birch"])), (a, b)))
        self.assertEqual(
            [(p.distance, p.clear) for p in places], [(1, True), (3, False), (1, True)]
        )

    def test_slot(self) -> None:
        """Recognize either candidate slot using only the shared adjacent Masses."""
        self.assertEqual(span(["Ka", "M", ".", "Nu", "ka"], "nu"), (0, 4))
        direct = Origin(1, 2, 0, 3)
        self.assertEqual(direct.place(2, [3]), 1)
        self.assertEqual(direct.place(1, [3]), 0)
        self.assertEqual(direct.place(2, []), 0)
        before = Origin(1, 0, 3, 2)
        self.assertEqual(before.place(2, [4, 3, 8]), -1)
        self.assertEqual(before.place(2, [4, 8]), 1)
