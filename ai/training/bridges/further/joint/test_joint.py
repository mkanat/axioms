"""Check the held opportunities, book assignment, reversal and continuation."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard-library tests.

from __future__ import annotations

import tempfile
import unittest
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.further.joint.align import (
    Exchange,
    Inventory,
    Triple,
    candidates,
    disjoint,
    spread,
)
from ai.training.bridges.further.joint.checks import choose, pattern
from ai.training.bridges.further.joint.confirm import validate
from ai.training.bridges.further.joint.exposure import SAMPLES, Margin, collect
from ai.training.bridges.further.joint.phrase import collection, continue_from, hits
from ai.training.bridges.further.joint.propose import Trial, changed
from ai.training.bridges.further.joint.results import Result, forward, matched, reverse
from ai.training.bridges.further.joint.windows import varied
from ai.training.bridges.probe import Evidence
from ai.training.bridges.propose import Offer
from ai.training.bridges.sets import Words
from ai.training.completion.index import Index, build

if TYPE_CHECKING:
    from ai.training.bridges.further.joint.align import Positions
    from ai.training.bridges.sets import Link

KEYS = ((0, -1), (1, -1), (2, 1))
WORDS = ("x", "y", "z")
ROW = Triple(
    WORDS,
    (
        Exchange(0, -1, 0, 1, 1, 9, 11, 14),
        Exchange(1, -1, 0, 1, 1, 4, 5, 7),
        Exchange(2, 1, 0, 1, 2, 50, 51, 52),
    ),
)
TRIAL = Trial(
    ROW,
    (5, 3, 4, 6, 4, 5),
    {"original": 1, "alternative": -1},
    [
        Offer(0, 1, 0, 1, "own", 2, 2, 2),
        Offer(0, 1, 1, 1, "first", 6, 4, 2),
        Offer(0, 1, 1, 2, "later", 4, 4, 15),
        Offer(0, 1, 2, 1, "second", 4, 4, 21),
        Offer(0, 1, 2, 2, "rare", 3, 3, 41),
    ],
)


def sample(entries: dict[Link, tuple[int, int, int]]) -> Inventory:
    """Make observations under exactly the requested original identities."""
    root = Words(("one", "two", "three", "four"), 0, 0, 0, Fraction(1, 2))
    members: dict[str, Positions] = {w: {} for w in WORDS}
    cells: dict[Link, list[list[str]]] = {}
    for h, indices in entries.items():
        cells[h] = [[] for _ in range(4)]
        for w, i in zip(WORDS, indices, strict=True):
            if i >= 0:
                members[w][h] = i
                cells[h][i].append(w)
    return Inventory(members, cells, {"x": 100, "y": 5, "z": 10}, [root] * 7, set())


class DesignTest(unittest.TestCase):
    """Test which alignments genuinely compare the same opportunities."""

    def test_evidence(self) -> None:
        """Reject any direct exchange, shared member or additional shared sign."""
        entries = {KEYS[0]: (0, 1, 1), KEYS[1]: (0, 1, 1), KEYS[2]: (0, 1, 2)}
        good = sample(entries)
        self.assertEqual(list(candidates("x", good)), [(WORDS, KEYS)])
        for e in combinations(WORDS, 2):
            self.assertEqual(list(candidates("x", good._replace(avoid={e}))), [])
        for h, other in [
            ((0, 1), (0, 1, 2)),
            ((3, 1), (0, 0, 2)),
            ((4, -1), (0, -1, 2)),
        ]:
            self.assertEqual(list(candidates("x", sample({**entries, h: other}))), [])
        good.size["z"] = 11
        self.assertEqual(list(candidates("x", good)), [])

    def test_two(self) -> None:
        """Require both changes to disagree in the two-origin check."""
        a, b = KEYS[:2]
        self.assertEqual(
            list(candidates("x", sample({a: (0, 1, 2), b: (0, 1, 1)}))), []
        )
        self.assertEqual(
            list(candidates("x", sample({a: (0, 1, 2), b: (0, 1, 3)}))),
            [(WORDS, (a, b))],
        )
        shorter = ROW._replace(origins=ROW.origins[:2])
        self.assertEqual(disjoint([shorter, ROW]), [ROW])

    def test_distinct_books(self) -> None:
        """Reassign a witness when a later position leaves no direct choice."""
        first = ((1, 3), (2, 6))
        second = ((1, 4), (3, 7))
        third = ((1, 5), (3, 8))
        self.assertEqual(spread([first, second, third]), (6, 7, 5))
        self.assertIsNone(spread([second, second, third]))

    def test_earlier_choice(self) -> None:
        """Changing both shared decisions leaves the third as the deciding one."""
        self.assertEqual(pattern(ROW), ((2, 0, 1),))
        for k, n in enumerate((1, -1, 0)):
            self.assertEqual(choose(pattern(ROW), [1, 2, k]), n)
            self.assertEqual(changed(ROW, [(1,), (2,), (k,)]), n)
        self.assertEqual(changed(ROW, [(0,), (0,), (0, 1)]), 0)


class PositionsTest(unittest.TestCase):
    """Check support counts and exact later continuations."""

    def test_reversal(self) -> None:
        """Match counts before deciding which reverse offers to test."""
        ev = {
            ("x", "later", 1): Evidence(count=4, books=4),
            ("x", "second", 1): Evidence(count=2, books=2),
            ("y", "own", 1): Evidence(count=3, books=3),
            ("z", "own", 1): Evidence(count=1, books=1),
        }
        self.assertEqual(list(matched(TRIAL, 1)), [(TRIAL.offers[1], TRIAL.offers[3])])
        self.assertEqual(forward(TRIAL, ev, 1), Result(TRIAL, 1, 1, 0, 0))
        self.assertEqual(reverse(TRIAL, ev, 1), Result(TRIAL, 1, 0, 1, 0))
        self.assertEqual(reverse(TRIAL, ev, -1), Result(TRIAL, 0, 0, 0, 0))
        with self.assertRaisesRegex(ValueError, "Earlier"):
            validate("b", [TRIAL], ev)

    def test_variation(self) -> None:
        """Require both outside positions to differ across separate books."""
        self.assertFalse(varied({1: {(1, 1), (2, 2)}, 2: {(1, 2)}}))
        self.assertTrue(varied({1: {(1, 1), (2, 2)}, 2: {(1, 2)}, 3: {(0, 1)}}))

    def test_equal_counts(self) -> None:
        """Match earliest and latest positions without counting a book twice."""
        limits = [100, 200, 300, 400, 500]
        a = collect("y", [310, 120, 410, 320, 130, 99, 110, 210], limits)
        b = collect("z", [105, 201, 202, 215, 418], limits)
        m = Margin.between(a, b)
        self.assertEqual(m, (5, {0: 1, 1: 1, 3: 1}))
        self.assertEqual(m.available(a), set(SAMPLES))
        values = m.retain(a, limits, [110, 120, 310, 320, 410])
        self.assertEqual([values[k] for k in SAMPLES], [3, 2, 2, 2, 1])
        with self.assertRaisesRegex(ValueError, "Unknown"):
            m.retain(a, limits, [99])
        scarce = collect("z", [110, 212], limits)
        reduced = Margin.between(a, scarce)
        self.assertEqual(reduced.available(a), set(SAMPLES) - {"first"})
        empty = Margin.between(a, collect("z", [], limits))
        self.assertEqual(empty.available(a), {"all"})

    def test_phrase(self) -> None:
        """Never cross a paragraph end, and stop cycles before reusing an anchor."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "rows").write_text(
                "y first last\nx first last\nx first\nlast word\n", encoding="utf-8"
            )
            build(path / "rows", path)
            table = Index(path)
            a = TRIAL.offers[1]
            b = TRIAL.offers[3]
            self.assertEqual(collection(table, a), ("first", "last"))
            self.assertEqual(
                sorted(hits(table, table.starts[1], "x", ("first", "last"))), [1, 2]
            )
            self.assertEqual(
                continue_from(
                    {"x": (a, b), "first": (a._replace(word="x"), b)}, "x", 0
                ),
                ("first", "x"),
            )
