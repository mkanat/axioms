# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Distinguish literal readback, a shared source, a fresh return and an earlier End."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import cards, cycle, effects, judge, novel, verify


def small() -> tuple[cycle.Question, cycle.Panel]:
    """Make the aligned continuation contain the given words literally."""
    given = ("red", "boat")
    offers = {
        "prefix": cycle.Reply(cards.Answer("4", 2, "limit", ()), frozenset()),
        "aligned": cycle.Reply(cards.Answer("4", 2, "end", given), frozenset({1})),
        "reciprocal": cycle.Reply(
            cards.Answer("4", 2, "end", ("boat", "in", "red")), frozenset({2})
        ),
    }
    q = cycle.Question(4, ["moved"], given, ("old", "harbor"), offers)
    panel: cycle.Panel = {}
    for rule in cycle.RULES:
        panel[("prefix", rule)] = cycle.Recovery(1, "end", ("port",))
        panel[("aligned", rule)] = cycle.Recovery(1, "limit", given)
        panel[("reciprocal", rule)] = cycle.Recovery(2, "end", given)
    return q, panel


class TestRecovery(unittest.TestCase):
    """Test evidence separated from an author's withheld paragraph."""

    def test_donor(self) -> None:
        """The same returned text can be less informative when from the same source."""
        q, panel = small()
        a = cycle.votes(q, panel, "aligned")
        self.assertEqual(a["direct"], "aligned")
        self.assertEqual(a["linked_positions"], "reciprocal")
        self.assertEqual(a["independent_linked"], "aligned")
        total = cycle.Totals()
        total.add(q, panel, "reciprocal", "linked_positions")
        self.assertEqual(
            (total.recovered, total.same_donor, total.new_other), (1, 1, 0)
        )
        panel[("reciprocal", "linked_positions")] = cycle.Recovery(3, "end", q.d)
        self.assertEqual(
            cycle.votes(q, panel, "aligned")["independent_linked"], "reciprocal"
        )
        total.add(q, panel, "reciprocal", "linked_positions")
        self.assertEqual(
            (total.recovered, total.same_donor, total.new_other), (2, 1, 1)
        )

    def test_position(self) -> None:
        """Only a proposed End provides an origin for comparison from the right."""
        given = ("green", "ferry")
        response = cycle.Recovery(0, "limit", ("green", "river", "ferry"))
        self.assertEqual(response.order(given), (False, 1))
        self.assertEqual(response._replace(status="end").order(given), (False, 2))
        self.assertEqual(cycle.Recovery(1, "limit", given).order(given), (False, 2))
        self.assertEqual(cycle.Recovery(1, "end", given).order(given), (True, 4))

    def test_returns(self) -> None:
        """The same literal response via two methods may be counted once for exposure."""
        counter = novel.Outcome()
        counter.add(
            novel.Earlier(prose=False, short=False, new_mass=True),
            hit=True,
            copy=True,
            width=False,
        )
        counter.add(
            novel.Earlier(prose=False, short=True, new_mass=False),
            hit=True,
            copy=False,
            width=True,
        )
        counter.add(
            novel.Earlier(prose=False, short=False, new_mass=False),
            hit=False,
            copy=False,
            width=True,
        )
        self.assertEqual(
            (counter.correct_absent, counter.correct_novel, counter.correct_joined),
            (2, 1, 0),
        )
        self.assertEqual(
            (counter.n, counter.novel, counter.joined, counter.differs), (3, 2, 1, 1)
        )

    def test_evidence(self) -> None:
        """Check exact answer agreement and evidence for another earlier occupant separately."""
        self.assertEqual(effects.supporters(1, 1), "one")
        self.assertEqual(effects.supporters(8, 1), "different")
        self.assertEqual(effects.supporters(3, 2), "some")
        self.assertEqual(effects.supporters(2, 2), "unanimous")
        with self.assertRaises(ValueError):
            effects.supporters(0, 1)
        current = judge.grade(cards.Answer("4", 2, "end", ("correct",)), ("correct",))
        old = judge.grade(cards.Answer("4", 2, "end", ("different",)), ("correct",))
        panel = judge.Panels()
        for g in ("all", "placed", "placed_some", "placed_some_varied", "varied"):
            panel.cells[(g, "reciprocal", "aligned")].add(current, old)
            panel.cells[(g, "aligned", "reciprocal")].add(old, current)
        with TemporaryDirectory() as temporary:
            target = Path(temporary) / "paired.tsv"
            panel.save(target)
            records = verify.table(target)
            verify.paired(records)
            self.assertEqual(verify.placements(records), 1)
            records[("all", "aligned", "reciprocal")]["down1"] = 0
            with self.assertRaisesRegex(ValueError, "Directional"):
                verify.paired(records)
            del records[("varied", "reciprocal", "aligned")]
            with self.assertRaisesRegex(ValueError, "Incomplete placement"):
                verify.placements(records)


if __name__ == "__main__":
    unittest.main()
