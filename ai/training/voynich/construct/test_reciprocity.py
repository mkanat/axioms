"""Audit directional transfers, independent witnesses and the five-round feedback."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter

from . import data
from .promotion import PAIR, SEED, trace
from .reciprocity import (
    Run,
    borrow,
    choices,
    edges,
    encode,
    exchange,
    observed,
    similarity,
)
from .reciprocity_score import credit, parts
from .similarity import Alignment


class TestCycle(unittest.TestCase):
    """Small examples with known projections."""

    def test_directions(self) -> None:
        """Duplicated ordered contacts count once. A blocked column never reappears."""
        raw = {"x": {"+1a", "-1a"}, "a": {"-1x"}}
        guess = borrow(raw, {("a", "b")}, {"-1b"})
        self.assertEqual(guess, {"x": {"+1b"}})
        self.assertEqual(edges(guess), {("b", "x")})
        self.assertEqual(edges(raw), {("x", "a"), ("a", "x")})
        self.assertEqual(borrow(raw, {("a", "c")}, set()), {"x": {"+1c", "-1c"}})

    def test_unique(self) -> None:
        """High confidence never resolves a tied first choice by spelling."""
        pool = {"a": {"b", "c"}, "b": {"a"}, "c": {"a"}}
        rows = {"a": 7, "b": 3, "c": 5}
        self.assertEqual(choices(rows, pool, unique=True), set())
        self.assertEqual(choices(rows, pool, unique=False), {("a", "b")})
        self.assertEqual(similarity(3, 5), 1 / 3)
        self.assertEqual(credit([1.0, 0.5], [0.5, 0.0]), 0.875)

    def test_shuffle(self) -> None:
        """Keep all participants and rotate even when bins are singletons."""
        pairs = {("a", "b"), ("c", "d")}
        self.assertEqual(exchange({("a", "b")}, Counter()), {("a", "b")})
        other = exchange(pairs, Counter({"a": 1, "b": 3, "c": 7, "d": 10}))
        self.assertFalse(other & pairs)
        self.assertEqual(sorted(w for pair in other for w in pair), list("abcd"))

    def test_replay(self) -> None:
        """A new agreement supported by four replays can enter only in round two."""
        raw = {
            "a": {"+1p", "-1q"},
            "b": {"+1p", "-1q"},
            "x": {"+1a", "-1z"},
            "y": {"+1b", "-1z"},
            "w": {"-1x"},
        }
        pool = {"a": {"b"}, "b": {"a"}, "x": {"y"}, "y": {"x"}}
        model = Alignment([], set(), [raw, raw], {})
        index: dict[str, int] = {}
        run = Run(
            model,
            pool,
            Counter({("a", "b"): 4}),
            [(raw, {})] * 4,
            Counter(),
            encode(raw, pool, index),
            index,
        )
        locked = list(run.cycle("chain", "unanimous"))
        replay = list(run.cycle("chain", "replay"))
        self.assertEqual(locked[0], replay[0])
        self.assertEqual(locked[1][3], set())
        self.assertEqual(replay[1][3], {("w", "y")})
        self.assertFalse(replay[2][3])
        self.assertEqual(raw["x"], {"+1a", "-1z"})
        self.assertEqual(run.votes[("x", "y")], 0)

    @unittest.skipUnless(data.SOURCE.is_file(), "Local ZL3b source")
    def test_promotion(self) -> None:
        """Check the actual witnesses, the transfer and the fifth-round stopping point."""
        train, held = data.divide(data.SOURCE, "s0")
        training = data.lines(train)
        run = Run.learn(training, parts("eva", "s0"))
        self.assertEqual([r[-1] for r in trace(run, [("-", "-"), SEED])], [2, 4])
        witnessed = observed(training)
        actual = observed(data.lines(held))
        self.assertTrue({("air", "am"), ("ain", "y")} <= witnessed)
        rounds = list(run.cycle("chain", "replay"))
        self.assertIn(("air", "chedy"), rounds[0][3])
        self.assertNotIn(("air", "chedy"), actual)
        self.assertEqual(len(rounds[1][3]), 90)
        self.assertEqual(rounds[1][3] & actual, {("ain", "am"), ("air", "y")})
        self.assertTrue(all(not r[3] for r in rounds[2:]))
        self.assertTrue(all(r[3].isdisjoint(witnessed) for r in rounds))
        self.assertEqual(run.votes[PAIR], 2)
