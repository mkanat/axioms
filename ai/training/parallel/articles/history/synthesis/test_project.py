"""Exercise changes of origin and the two-word guarantee."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from ai.training.parallel.articles.history.synthesis.assess import audit
from ai.training.parallel.articles.history.synthesis.construct import predict
from ai.training.parallel.articles.history.synthesis.project import History
from ai.training.parallel.articles.origins import END

OPENING = ("Two", "teams", "from", "Red")


def previous(*additional: str) -> History:
    """Place the two Collections in one source and the ending in another."""
    h = History()
    rows = (
        "Two teams from Blue Finch played today .",
        "Try Blue Finch , then Red Apple Tree , together .",
        *additional,
    )
    for i, row in enumerate(rows):
        h.add(i, tuple(row.split()))
    return h


class Combination(unittest.TestCase):
    """Verify the constraints without reading article data."""

    def test_unequal_extents(self) -> None:
        """A common boundary permits different interval lengths."""
        h = previous()
        p = predict(h, "1", 2, OPENING)
        if p is None:
            self.fail("Missing combination")
        audit(p, h)
        self.assertTrue(p.winner.strong())
        self.assertEqual((p.winner.u, p.winner.v, p.winner.stop), (1, 2, 3))
        self.assertEqual(
            p.answers["join"], ("Apple", "Tree", "played", "today", ".", END)
        )
        self.assertEqual(p.answers["one"], ("Apple", "played", "today", ".", END))
        self.assertNotEqual(p.answers["direct"], p.answers["join"])

    def test_one_paragraph_could_supply_both(self) -> None:
        """Reject a second source if any one paragraph contains both words."""
        h = previous("APPLE played today .")
        self.assertIsNone(predict(h, "1", 3, OPENING))

    def test_conflicting_occurrence(self) -> None:
        """A new extension must fit every earlier occurrence of the last Mass."""
        h = previous("Red rock .")
        self.assertIsNone(predict(h, "1", 3, OPENING))

    def test_witness_scope(self) -> None:
        """An intervening witness expires after the specified context window."""
        h = History()
        h.add(0, ("Blue", "Finch", ",", "Red", "Apple", ","))
        for i in range(1, 64):
            h.add(i, ("other",))
        h.add(64, ("Two", "teams", "from", "Blue", "Finch", "played", "today", "."))
        self.assertIsNone(predict(h, "1", 65, OPENING))


if __name__ == "__main__":
    unittest.main()
