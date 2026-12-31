# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check early periodicity, ordinary continuations and single licensed changes of origin."""

from __future__ import annotations

import unittest
from io import StringIO
from itertools import product
from typing import TYPE_CHECKING, ClassVar, override
from unittest.mock import Mock, patch

from ai.training.interval_end import test_intervals as tiny
from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.open.cycles.ledger import METHODS, check, complete
from ai.training.interval_end.open.cycles.proof import (
    RULES,
    Column,
    Path,
    Runner,
    Turn,
    rotate,
    turn,
)
from ai.training.interval_end.open.cycles.score import classify, correct
from ai.training.interval_end.open.cycles.survey import Opening, Phases, record
from ai.training.interval_end.open.write import LIMIT, Writer

if TYPE_CHECKING:
    from ai.training.interval_end.open.cycles.proof import Tokens


def winner(t: int) -> Column:
    """Describe a corroborated column with one possible follower."""
    return Column(t, 8, 8, 8 if t == 0 else 0, supported=True)


class Synthetic(Runner):
    """Alternate 4 and 5 forever, unless an observed choice leads to 7 or End."""

    steps: ClassVar[dict[int, int]] = {4: 5, 5: 4, 7: 0, 9: 9}

    @override
    def next(self, state: Tokens) -> Tokens:
        return (self.steps.get(state[-1], 4),) * len(RULES)

    @override
    def collect(self, c: Tokens) -> tuple[Column, dict[int, Column]]:
        if c == (4, 5):
            return winner(4), {8: winner(7), 5: winner(0)}
        if c == (5, 4):
            return winner(5), {4: winner(7)}
        if c == (9,):
            return winner(9), {9: winner(0)}
        raise ValueError("Unexpected phase")


class Certificates(unittest.TestCase):
    """Retain visible tokens when identifying the earliest full period."""

    def test_first_turn(self) -> None:
        """Distinguish a supplied, partially supplied and generated Collection."""
        w = Synthetic(Mock(spec=Writer))
        for given, at in (((1, 8), 2), ((1, 8, 4), 1), ((1, 8, 4, 5), 0)):
            path = w.run(given)
            check(given, path)
            self.assertEqual(path.period, 2)
            self.assertEqual(turn(given, path), Turn(at, (4, 5), 8))
        self.assertEqual(rotate((5, 4)), (4, 5))
        self.assertEqual(w.run((1, 8), length=6).status(), "open")
        self.assertEqual(w.run((7,)).status(), "end")

    def test_minimal(self) -> None:
        """A later multiple of the period is not the first repeated full input."""
        given = (1, 8)
        with self.assertRaises(ValueError):
            check(given, Path((4, 5) * 15, 4))
        with self.assertRaises(ValueError):
            check(given, Path((4, 5), 2))
        with self.assertRaises(ValueError):
            turn(given, Path((4, 5), 2))
        with self.assertRaises(ValueError):
            check(given, Path((4, 5, 0, 6)))

    def test_earliest_proof(self) -> None:
        """A 15-token prompt can settle the entire future in one generated step."""
        w = Synthetic(Mock(spec=Writer))
        given = (9,) * (LIMIT + 1)
        path = w.run(given)
        self.assertEqual(path, Path((9,), 1))
        self.assertEqual(path.through(5), (9,) * 5)
        check(given, path)
        result = w.repair(given, path, turn(given, path))
        self.assertEqual(result["cycle"].path, path)
        self.assertEqual(result["shift"].path, path)
        self.assertEqual(result["before"].path, Path((0,)))
        self.assertEqual(result["after"].path, Path((9, 0)))

    def test_all_small_periods(self) -> None:
        """Compare the backward walk with every possible first turn by direct enumeration."""
        for p in range(1, 5):
            for c in product((4, 5), repeat=p):
                for tail in product((4, 5), repeat=4):
                    given = (8, *tail)
                    path = Path(c * (LIMIT + 1), p)
                    actual = turn(given, path)
                    earlier = []
                    for j in range(p + 1):
                        history = given + path.issued[:j]
                        phase = history[-p:]
                        if path.issued[j : j + p] == phase:
                            earlier.append(Turn(j, phase, history[-p - 1]))
                    self.assertEqual(actual, earlier[0])

    def test_realignment(self) -> None:
        """Use the actual preceding Mass separately from the periodic predecessor."""
        w = Synthetic(Mock(spec=Writer))
        given = (1, 8)
        path = w.run(given)
        result = w.repair(given, path, turn(given, path))
        self.assertEqual(result["cycle"].path, path)
        self.assertEqual(result["before"].path, Path((4, 5, 7, 0)))
        self.assertEqual(result["inside"].path, Path((4, 5, 0)))
        self.assertEqual(result["shift"].path, path)
        self.assertEqual(result["after"].path, Path((4, 5, 4, 7, 0)))

    def test_inventory(self) -> None:
        """Recover choices from the sealed record before comparing to actual End."""
        w = Synthetic(Mock(spec=Writer))
        given = (1, 8, 4, 5)
        phases = Phases([(4, 5)])
        self.assertTrue(phases.present([5, 4, 1], 2))
        self.assertFalse(phases.present([5, 4, 1], 3))
        q = Opening(0, 4, given, sample=False, candidate=True)
        f = StringIO()
        self.assertTrue(record(f, w, phases, q))
        _, _, _, *fields = f.getvalue().split()
        case = complete(q, w.run(given), fields, visible=True)
        outcomes = classify(case, (7, 0), 1)
        self.assertEqual(set(outcomes), set(METHODS))
        self.assertEqual(outcomes["before"].hits, 6)
        self.assertTrue(outcomes["before"].timing)
        self.assertEqual(outcomes["end"].hits, 0)
        self.assertEqual(outcomes["refuse"].hits, 0)
        self.assertEqual(correct(case.paths["joint"], (4, 5, 0)), 2)


class Origins(unittest.TestCase):
    """Check grouped +1 counts against individual observed positions in B."""

    w: ClassVar[Runner]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Use the same four-book fixture as the original observation tests."""
        tiny.Fixture.setUpClass()
        cls.addClassCleanup(tiny.Fixture.doClassCleanups)
        cols = tiny.Fixture.c
        boundary = [(str(i), cols.table.starts[96 * i]) for i in range(4)]
        with patch(
            "ai.training.interval_end.after.evidence.training", return_value=boundary
        ):
            cls.w = Runner(Writer(Memory(cols)))

    def test_counts(self) -> None:
        """No left extension may cross a paragraph boundary."""
        w = self.w
        tab = w.writer.c.table
        c = tuple(tab.encode(["apple", "gate", "gate", "."]))
        base, leads = w.collect(c)
        self.assertTrue(base.supported)
        self.assertEqual(base.token, 0)
        self.assertEqual(base.total, base.ends)
        self.assertNotIn(0, leads)
        for a, group in leads.items():
            extended, _ = w.collect((a, *c))
            self.assertEqual(extended, group)
        self.assertEqual(w.collect(c), (base, leads))
