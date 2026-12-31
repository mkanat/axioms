# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the independent witness and tally logic on invented examples."""

from __future__ import annotations

import unittest
from struct import pack

from ai.training.prose.joint.check.collect import PROBE, draw, probe
from ai.training.prose.joint.check.count import Group
from ai.training.prose.joint.check.hold import (
    Group as Comparable,
)
from ai.training.prose.joint.check.hold import (
    exclusions,
)
from ai.training.prose.joint.check.mirror import Trial, triggered
from ai.training.prose.joint.check.orders import (
    ORIGINAL,
    STRICT,
    Choice,
    Effect,
    Query,
    Totals,
    compare,
)
from ai.training.prose.joint.check.replay import (
    CHOICES,
    END,
    LIMIT,
    Audit,
    Offer,
    Record,
    Training,
    ballots,
    offers,
    verify_masks,
)
from ai.training.prose.joint.check.sample import Inventory, observation


def one(address: int, word: str, *distances: int) -> Offer:
    """Construct a direct offered word with ordinary supports."""
    return Offer(address, word, frozenset(distances), frozenset())


class Placement(unittest.TestCase):
    """Check the signed offsets, width gate and paragraph edges."""

    def test_literal(self) -> None:
        """A continuous match must stay in one paragraph."""
        train = Training(
            [("a", "b"), ("c", "d", "e", "f", "g", "h", "i", "j", "k", "l")]
        )
        self.assertEqual(train.literal(("a", "b", "c")), 1)
        self.assertEqual(train.literal(tuple("bcdefghijkl")), 10)
        self.assertEqual(train.literal(("a", "q")), 0)

    def test_origin(self) -> None:
        """Require room for a gap and resolve equal frequencies toward the cut."""
        train = Training([("a", "b", "c", "d")])
        self.assertEqual(train.anchor(("a", "b", "c", "d"), 1), 3)
        self.assertEqual(train.anchor(("a", "b", "c", "d"), 3), 0)
        self.assertEqual(train.anchor(("a", "?", "?", "d"), 1), 4)
        self.assertEqual(train.anchor(("a",) + ("?",) * 8, 0), 0)

    def test_ceiling(self) -> None:
        """The count cap permits 2,048 exactly."""
        prefix = ("a", "?")
        self.assertEqual(Training([("a",) * LIMIT]).anchor(prefix, 0), 2)
        self.assertEqual(Training([("a",) * (LIMIT + 1)]).anchor(prefix, 0), 0)

    def test_boundary(self) -> None:
        """Keep a terminal offer, omit a vote that would cross End."""
        train = Training([("x", "b"), ("x",), ("c", "b", "a")])
        replies = list(offers(("x", "b"), 2, train.by_word["x"]))
        self.assertEqual(replies, [Offer(4, END, frozenset({1}), frozenset({1}))])
        self.assertEqual(ballots(replies)[0], Record(4, 1, 1, 1, 0, 1))

    def test_reflection(self) -> None:
        """Fix X and the latest Mass, reversing the other three positions."""
        train = Training([("d", "b", "x", "a", "e", "y")])
        (proposal,) = offers(("a", "b", "x", "d", "e"), 3, train.by_word["x"])
        self.assertEqual(proposal.matches, {1, 4})
        self.assertEqual(proposal.mirrored, {1, 2, 4, 5})
        verify_masks(pack("<4I", 0, 7, 9, 27), Audit(), [proposal])
        with self.assertRaises(ValueError):
            verify_masks(pack("<4I", 0, 7, 9, 26), Audit(), [proposal])

    def test_clipping(self) -> None:
        """Discard neighboring paragraphs on both sides of a collected origin."""
        seq = (105, 8, 9, 2, 0, 4, 5, 1, 10, 20, 0, 1)
        site = observation(memoryview(pack("<12I", *seq)).cast("I"))
        self.assertEqual(site, (("4", "5", "1", "10", "20"), 3, 102))


class Counting(unittest.TestCase):
    """Make disagreement between per-cell, pooled and same-row support explicit."""

    def test_tally(self) -> None:
        """Merging distinct positions can favor the candidate with no strong row."""
        raw = [
            one(10, "red", 1),
            one(20, "blue", 1, 2),
            one(30, "red", 3),
            one(40, "red", 4),
        ]
        result = dict(zip(CHOICES, ballots(raw), strict=True))
        self.assertEqual(result["cells"], Record(10, 3, 3, 3, 0, 1))
        self.assertEqual(result["together"], Record(20, 1, 1, 2, 0, 1))
        self.assertEqual(result["counts"], Record(10, 3, 5, 1, 0, 2))
        self.assertEqual(result["priority"], Record(20, 1, 1, 18, 0, 1))
        self.assertEqual(result["end_pair"], Record(10, 1, 2, 1, 1, 2))
        self.assertEqual(result["reversed"], Record())

    def test_tie(self) -> None:
        """Choose the first maximal site, excluding earlier inferior support."""
        rows = [one(7, "b", 1, 3), one(3, "a", 1), one(5, "b", 4), one(8, "a", 1, 2)]
        result = dict(zip(CHOICES, ballots(rows), strict=True))
        self.assertEqual(result["together"], Record(7, 1, 2, 2, 1, 2))
        self.assertEqual(result["continuous"], Record(8, 1, 1, 18, 0, 1))

    def test_sample(self) -> None:
        """Select distinct indices with no dependence on the proposed word."""
        self.assertEqual(draw(3, 7, "test"), [0, 1, 2])
        selection = draw(2048, 64, "test")
        self.assertEqual([i // 32 for i in selection], list(range(64)))
        self.assertEqual(PROBE.unpack(probe((10, 11))), (0, 0, 0, 0, 0, 10, 11))
        self.assertEqual(PROBE.unpack(probe(tuple(range(10)))), tuple(range(3, 10)))

    def test_page_sign(self) -> None:
        """A gain and loss on one article cancel, unlike two gains on another."""
        group = Group()
        group[1].original(4, 2)
        group[1].issue(2, 1, 2)
        group[1].issue(1, 1, 2)
        group[2].original(3, 0)
        group[2].issue(2, 1, 2)
        group[2].issue(2, 1, 2)
        self.assertEqual(group.summary(), (2, 7, 4, 4, 2, 4, 3, 1, 1, 0, 2, 0))


class Permutations(unittest.TestCase):
    """Separate evidence gates from reordering a fixed set of earlier positions."""

    # A repeated word and a frequency tie behind the original X.
    vote = Record(123, 1, 3, 17, 1, 3)
    q = Query(0, 1, 4, (7, 3, 3, 2, 1, 8, 9, 10), 11, vote, vote)

    def test_ties(self) -> None:
        """Do not permit moving an equally frequent rival ahead of X."""
        inventory = Inventory.__new__(Inventory)
        inventory.frequencies = memoryview(pack("<9I", 0, 1, 1, 2, 0, 0, 0, 2, 2)).cast(
            "I"
        )
        self.assertEqual(self.q.free(), (9, 8, 2, 3, 3, 7))
        self.assertEqual(self.q.possible(), 360)
        self.assertEqual(self.q.preserving(inventory), 48)

    def test_gate(self) -> None:
        """A stronger raw rank can still fail without any rightmost support."""
        self.assertTrue(triggered(self.vote.rank, 1))
        self.assertFalse(triggered(self.vote.rank, 2))
        self.assertFalse(triggered(24, 1))
        case = Trial(0, 4, self.vote, self.vote, left=True, right=True)
        self.assertEqual(
            exclusions(case, self.q.prefix), (True, True, False, True, True)
        )
        self.assertEqual(
            exclusions(case, (1, 2, 2, 10)), (False, False, False, True, True)
        )
        self.assertEqual(
            exclusions(case._replace(right=False), self.q.prefix),
            (False, False, False, True, True),
        )

    def test_order(self) -> None:
        """Silence, End and accidental inclusion of the actual choice differ."""
        old, actual = 13, 0
        alt = [
            Choice(0, 0, 0, Record()),
            Choice(0, STRICT, 0, self.vote),
            Choice(0, 0, 11, self.vote),
            Choice(0, 0, 0, self.vote._replace(rank=24)),
        ]
        self.assertEqual(compare(self.q, alt, old, actual), Effect(4, 2, 1, 2, 1, 0))
        self.assertEqual(compare(self.q, alt, old, old), Effect(4, 2, 1, 2, 2, 2))
        with self.assertRaises(ValueError):
            compare(self.q, [Choice(0, ORIGINAL, 11, self.vote)], old, actual)

    def test_means(self) -> None:
        """A shorter prefix has equal weight even with few possible orders."""
        totals = Totals(effects=[Effect(1, 1, 1, 1, 0, 1), Effect(4, 1, 0, 0, 2, 3)])
        self.assertEqual(totals.expectation(), (1.25, 1, 1, 0.5, 1.75))
        matched = Comparable()
        matched.add(1, hold=True)
        matched.add(-1, hold=False)
        matched.add(-1, hold=True)
        self.assertAlmostEqual(matched.expected(), -2 / 3)
        self.assertEqual(matched.observed, 0)
