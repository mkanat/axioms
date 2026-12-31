# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check occurrence interventions and the extra descriptive audits with small fixtures."""

from __future__ import annotations

import unittest

from ai.training.editions.discover.audit_training import qualifies
from ai.training.editions.discover.diagnostic import modify
from ai.training.editions.discover.measure import Card
from ai.training.editions.discover.panel import witnessed
from ai.training.editions.discover.proximity import farther
from ai.training.editions.discover.reading import Item
from ai.training.editions.discover.sensitivity import Event, Position
from ai.training.editions.discover.trace import Rule


class Audits(unittest.TestCase):
    """Keep later checks separate from the frozen scoring tests."""

    def test_change_one_permission(self) -> None:
        """A repeated x at another position still has all its original partners."""
        words = ("x", "x")
        t = Item("competing", 0, 1, 1, 0, "x", "a", "b", weaker=False)
        rule = Rule("gap_either", {("x", "a"), ("x", "b")}, {"x": 3, "a": 4, "b": 2}, 8)
        q, drop = modify(words, t, rule, add=False)
        s, only = modify(words, t, rule, add=True)
        self.assertEqual(q, s)
        self.assertEqual(drop.compare(q, ("a", "a")).path, ((0, 1),))
        self.assertEqual(only.compare(s, ("a", "a")).path, ((1, 1),))
        self.assertEqual(drop.compare(q, ("a", "b")).score, 5)
        self.assertEqual(only.compare(s, ("a", "b")).score, 3)
        for system in (drop, only):
            self.assertEqual(system.compare(q, words).score, 6)
            self.assertEqual(system.counts(q), rule.counts(words))

    def test_new_origins(self) -> None:
        """Repetition and broad words cannot substitute for two different narrow words."""
        rule = Rule("edge", {("x", "a"), ("y", "b")}, {}, 2)
        self.assertTrue(qualifies(("x", "y"), ("a", "b"), rule, set()))
        self.assertFalse(qualifies(("x", "x"), ("a", "a"), rule, set()))
        self.assertFalse(qualifies(("x", "y"), ("a", "b"), rule, {"b"}))
        self.assertFalse(qualifies(("x", "y"), ("b", "a"), rule, set()))

    def test_at_one_edge(self) -> None:
        """Count the interval once even if a later occurrence supplies the edge."""
        self.assertTrue(witnessed("x", "y", ("x",), ("p", "y"), edge=True))
        self.assertTrue(
            witnessed("x", "y", ("x", "q", "x"), ("p", "y", "q", "y"), edge=True)
        )
        self.assertFalse(witnessed("x", "y", ("x",), ("p", "y", "q"), edge=True))
        self.assertTrue(witnessed("x", "y", ("x",), ("p", "y", "q"), edge=False))

    def test_scaled_token_centers(self) -> None:
        """Estimate relative locations on unequal-length rows."""
        positions = {0: Card(0, 0, "a", 1, 0, 0, clear=True, left_size=4, right_size=8)}
        example = {"row": "0", "i": "2", "j": "2", "k": "5"}
        self.assertTrue(farther(example, positions))
        self.assertFalse(farther(example | {"j": "5", "k": "2"}, positions))
        with self.assertRaises(ValueError):
            farther(example | {"j": "4"}, positions)

    def test_link_event(self) -> None:
        """The same change can matter differently with other permissions present."""
        tie = Position(0, 2)
        win = Position(0, 1)
        loss = Position(1, 1)
        case = Event(0, ("x", "a"), tie, win, win, loss)
        self.assertEqual(case.effects(), (1, -1))
        self.assertTrue(case.changed())
        self.assertFalse(Event(1, ("x", "a"), tie, loss, win, win).changed())


if __name__ == "__main__":
    unittest.main()
