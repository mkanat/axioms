# ruff: file-ignore[pytest-unittest-assertion]
"""Test controlled source ambiguity and the extra depth condition."""

from __future__ import annotations

import unittest

from ai.training.editions.write.ledger import MAIN, METHODS
from ai.training.editions.write.run import Direction
from ai.training.editions.write.senses.examine import Study, Trial, pairs, panels


class MatchingTest(unittest.TestCase):
    """A later source Mass can distinguish readings of a shared word."""

    def test_ambiguity(self) -> None:
        """Require different futures and both answers outside both sources."""
        d = Direction("asv", "bbe")
        rows: dict[str, list[tuple[str, ...]]] = {
            "asv": [
                ("one", "bright", "star"),
                ("one", "bright", "girl"),
                ("one", "bright", "star"),
            ],
            "bbe": [
                ("one", "shining", "star"),
                ("one", "clever", "girl"),
                ("one", "luminous", "star"),
            ],
        }
        items = list(pairs(d, rows, set()))
        self.assertEqual(len(items), 2)
        assignments = panels(items)
        self.assertEqual(sum("disjoint" in group for _, group in assignments[d]), 1)
        q, names = assignments[d][0]
        self.assertEqual(q.source, "bright")
        self.assertTrue(q.fresh)
        self.assertEqual(q.common, 1)
        proof = Study()

        def reply(w: str, depth: int) -> Trial:
            offers = tuple(
                (w if k == MAIN else "bright",) for k, _ in enumerate(METHODS)
            )
            return Trial((w,), offers, simple=True, depth=depth)

        proof.add(q, names, reply(q.u, 3), reply(q.v, 2))
        proof.check()
        self.assertEqual(proof.counts[("simple", "strong")].exact, 1)
        self.assertNotIn(("reached", "strong"), proof.counts)
        proof.add(q, names, reply(q.u, 3), reply(q.v, 3))
        self.assertEqual(proof.counts[("reached", "strong")].exact, 1)

    def test_longer(self) -> None:
        """Preserve the longer common source when it follows X."""
        d = Direction("asv", "bbe")
        rows: dict[str, list[tuple[str, ...]]] = {
            "asv": [("our", "best", "known", "hat"), ("our", "best", "known", "road")],
            "bbe": [("our", "good", "hat"), ("our", "known", "road")],
        }
        (q,) = pairs(d, rows, {0})
        self.assertEqual(q.common, 2)
        self.assertFalse(q.clear)
        self.assertFalse(q.fresh)
