# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Verify conditioned columns, transfer controls and the two distinct prompt boundaries."""

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.interval_end.after.evidence import (
    Span,
    agreement,
    by_endpoint,
    learn,
    winner,
)
from ai.training.interval_end.after.score import trial, veto
from ai.training.interval_end.after.write import RULES
from ai.training.interval_end.observations import NONE, Direct
from ai.training.interval_end.population import Document

LETTERS = [False, *([True] * 24)]


def examples() -> list[Span]:
    """Vary the first interior word across three spellings in three separate books."""
    return [
        Span(book, (x, 9), (x, book, 0), 1 + int(x == 4))
        for book in range(1, 4)
        for x in (4, 5, 6)
        for _ in range(3)
    ]


class Contexts(unittest.TestCase):
    """Different alignments use different support and the same emitted prefix."""

    def test_transfer(self) -> None:
        """Distinguish a repeated spelling from a repeated position rule."""
        spans = examples()
        first = learn(spans, (), LETTERS)
        self.assertEqual(first.pooled, Direct(4, 9, 27))
        self.assertEqual(first.start[6], Direct(6, 9, 9))
        self.assertEqual(first.end[9], first.pooled)
        self.assertEqual(first.match, Direct(0, 27, 27))
        self.assertEqual(first.reverse, NONE)
        self.assertEqual(first.role[2], first.start[4])
        fixed = [s for s in spans if s.gap[0] == 4]
        self.assertEqual(agreement(fixed, 0, LETTERS, reverse=False), NONE)
        self.assertEqual(winner([s for s in spans if s.book == 1], 0), NONE)

    def test_complete_tail(self) -> None:
        """Require book corroboration even when an exact continuation was emitted."""
        pool = examples()
        self.assertEqual(learn(pool, (4,), LETTERS).pooled, NONE)
        self.assertEqual(learn(pool, (12,), LETTERS).pooled, NONE)
        forms = [s._replace(rest=(s.rest[0], 12, 0)) for s in pool]
        self.assertEqual(learn(forms, (4,), LETTERS).pooled, Direct(12, 9, 9))
        self.assertEqual(learn(forms, (5, 12), LETTERS).pooled, Direct(0, 9, 9))
        self.assertEqual(learn(forms, (5, 11), LETTERS).pooled, NONE)
        positions = {}
        by_endpoint(forms, (), positions)
        self.assertEqual(positions[(5, 12)], Direct(0, 9, 9))
        self.assertNotIn((12,), positions)


class Scoring(unittest.TestCase):
    """Use the same simple words to test supplied and generated endings."""

    def test_boundaries(self) -> None:
        """Treat a wrong first prediction as a failure regardless of later matches."""
        doc = Document("example", [[1, 2, 3, 4, 5, 6]], [[True] * 6])
        base = {
            "row": "0",
            "p": "4",
            "mode": "made",
            "z": "7",
            "before": "5",
            "opening": "1,2,3,4",
            "d": "2",
            "seen": "1",
            "full": "0",
            "xz": "1",
            **dict.fromkeys(RULES, "6,0"),
        }
        proposed = trial(doc, base)
        self.assertFalse(proposed.valid)
        self.assertFalse(proposed.exact("start", 1))
        counts: Counter[str] = Counter()
        veto(proposed, counts)
        self.assertEqual(counts["seen_different"], 1)
        self.assertEqual(counts["absent_pair"], 0)
        correct = trial(doc, {**base, "z": "5"})
        self.assertTrue(correct.exact("start", 5))
        visible = {**base, "mode": "visible", "p": "5"}
        with self.assertRaises(ValueError):
            trial(doc, visible)
        supplied = trial(doc, {**visible, "z": "5"})
        self.assertTrue(supplied.exact("start", 5))
        self.assertEqual(correct.ref, supplied.ref)
