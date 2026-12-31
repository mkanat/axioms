"""Mechanical checks on provenance, candidate generation and controls."""
# ruff: file-ignore[assert, no-self-use]

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.allpairs.expansions.discover import witnesses
from ai.training.allpairs.expansions.run import apply, choose, families


class Checks(unittest.TestCase):
    """Use toy spelling changes with arbitrary Masses."""

    def test_frame(self) -> None:
        """Duplicates count once. Crowded and disjoint exterior pairs stay out."""
        rows = ["a b z c d", "a b z c d", "a bz c d", "a bz c e"]
        items = [
            (i, tuple(row.split()), len(row.split())) for i, row in enumerate(rows)
        ]
        assert list(witnesses(items, 1)) == [(("b", "z"), "bz", 0, 2)]
        items.extend((i, ("a", x, "c", "d"), 4) for i, x in enumerate("hij", 4))
        assert list(witnesses(items, 1)) == []

    def test_transfer(self) -> None:
        """Count other stems only, restrict by origin and observe output first."""
        direct: dict[tuple[str, ...], Counter[str]] = {
            ("za", w): Counter({w + "z": 10}) for w in ("ab", "cd")
        }
        direct[("yo", "ef")] = Counter({"efz": 1})
        uses = Counter({"abz": 1, "ghz": 1})
        table = families(direct)
        assert list(apply(("za", "ab"), table, uses)) == []
        assert list(apply(("za", "ij"), table, uses)) == []
        assert list(apply(("yo", "gh"), table, uses)) == []
        (proposal,) = apply(("za", "gh"), table, uses)
        assert (proposal.output, proposal.count, proposal.pooled) == ("ghz", 2, 3)

    def test_choose(self) -> None:
        """Evidence dominates exposure, then lexical order."""
        assert choose(Counter(list("aabc")), Counter(list("bbbb"))) == "a"
        assert choose(Counter(list("abc")), Counter(list("ccbb"))) == "b"
