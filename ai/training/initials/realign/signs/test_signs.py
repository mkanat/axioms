"""Check the exact distinctions retained by the competing sign tables."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import unittest
from collections import Counter
from unittest.mock import patch

from ai.training.initials.controls import marked
from ai.training.initials.realign.paths import portion
from ai.training.initials.realign.signs import score
from ai.training.initials.realign.signs.compare import (
    METHODS,
    TRANSLATIONS,
    combination,
    merge,
    name,
    signs,
)
from ai.training.initials.realign.signs.score import Queries


class SignTests(unittest.TestCase):
    """Distinguish the evidence positions and the independently assigned references."""

    def test_distinctions(self) -> None:
        """Check the four marked cases while leaving punctuation untouched."""
        words = ("Ordinary", "a", "Order", "of", ",")
        words_to_skip = {"Order", "of", ","}
        key = signs(words, words_to_skip)
        self.assertEqual(key, "___UlSs.")
        self.assertEqual(
            key.translate(TRANSLATIONS["merged"]), marked(words, words_to_skip)
        )
        self.assertEqual(key.translate(TRANSLATIONS["case"]), marked(words, set()))
        self.assertEqual(key.translate(TRANSLATIONS["upper"]), "___UlSl.")
        self.assertEqual(key.translate(TRANSLATIONS["lower"]), "___UlUs.")

    def test_total(self) -> None:
        """Keep each row's count when two previously distinct columns coincide."""
        observed = Counter({("UlSs", "11"): 4, ("Ulss", "11"): 3, ("Ulss", "101"): 4})
        merged = merge(observed, "merged")
        self.assertEqual(merged, Counter({("Ulss", "11"): 7, ("Ulss", "101"): 4}))
        self.assertEqual(merge(observed, "separate"), observed)

    def test_sources(self) -> None:
        """Check that a label group never crosses a source half."""
        for i in range(4):
            group, half, subset = combination(str(i), "OBE")
            self.assertEqual(group, str(i))
            self.assertIn(group, half)
            self.assertTrue(subset.startswith(half))
            self.assertNotIn(str(i ^ 2), half)

    def test_names(self) -> None:
        """Require positive evidence and deterministic ties for the complete span."""
        cells = {"Order of Malta": [2, 0, 1], "of Malta": [2, 0, 3]}
        self.assertEqual(name(cells, 0), "Order of Malta")
        self.assertEqual(name(cells, 1), "")
        self.assertEqual(name(cells, 2), "of Malta")

    def test_labels(self) -> None:
        """Use only the other quarter and reject conflicting width evidence."""
        k = portion("305")
        row = {
            **dict.fromkeys(METHODS, "101"),
            "fold": str(k),
            "page": "305",
            "short": "OM",
            "prior": "Order of Malta",
            "masks": "11 101",
        }
        with patch.object(score, "markers", return_value={"01": set(), "23": set()}):
            q = Queries(
                {
                    (k, "OM", "of Malta"): 1,
                    (k ^ 2, "OM", "of Malta"): 1,
                    (k ^ 1, "OM", "Order of Malta"): 3,
                    (k ^ 1, "OM", "of Malta"): 2,
                }
            )
        q.add(row)
        self.assertEqual(q.total.hit["reverse"]["separate"], 1)
        self.assertEqual(q.total.n["start"], 0)
        self.assertEqual(q.conflict["start"], 1)


if __name__ == "__main__":
    unittest.main()
