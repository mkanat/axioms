# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Verify interval competition, whole-context objections and complete horizon scoring."""

from __future__ import annotations

import unittest
from collections import Counter
from typing import ClassVar, override
from unittest.mock import patch

from ai.training.interval_end import test_intervals as tiny
from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.observations import Direct
from ai.training.interval_end.open.chain import ALL, Hits, compare, through, verify
from ai.training.interval_end.open.compare import compare as compare_prompts
from ai.training.interval_end.open.scan import extend
from ai.training.interval_end.open.write import RULES, Decision, Offer, Writer, tokenize


def example(age: int, t: int, n: int, *, evidence: int = -1) -> Offer:
    """Supply a distinct spelling to make the selected source observable."""
    return Offer(Direct(t, n, 64), (8, 9), 9, age, 1, 2, evidence)


class Selection(unittest.TestCase):
    """Keep conflicting witnesses explicit even when a stronger proposal loses."""

    def test_suppression(self) -> None:
        """An entirely missing context is different from a contrary observation."""
        raw = example(-1, 4, 52, evidence=0)
        common = example(-1, 5, 39, evidence=1)
        now = example(0, 6, 42, evidence=0)
        old = example(1, 7, 37)
        state = Decision(2, Direct(3, 1, 8), raw, common, now, (old,))
        picks = state.choices()
        self.assertEqual(tuple(picks), RULES)
        self.assertEqual(picks["firm"], raw)
        self.assertIsNone(picks["pending"])
        self.assertEqual(picks["frequency"], common)
        self.assertEqual(picks["joint"], now)
        self.assertEqual(picks["guard"], old)
        self.assertEqual(picks["combined"], now)
        self.assertEqual(picks["exposure"], common)

    def test_preference(self) -> None:
        """Break exact ties by counts and recency before spelling ID."""
        current = example(0, 7, 32)
        old = example(4, 3, 32)
        self.assertTrue(current.beats(old))
        self.assertTrue(old._replace(cell=Direct(3, 48, 96)).beats(current))
        self.assertTrue(old._replace(cell=Direct(3, 3, 5)).beats(current))
        self.assertEqual(
            tokenize("old\n\nIt\u2019s one-word."), ["It's", "one-word", "."]
        )


class Horizons(unittest.TestCase):
    """Check that aggregation never crosses a paragraph or a wrong first step."""

    def test_exact_counts(self) -> None:
        """After the first miss, later matches cannot rescue an exact sequence."""
        seq = list(through([3, 1, 2, 3]))
        self.assertEqual(seq[0], Hits(3, 1, 0, 0))
        self.assertEqual(seq[1], Hits(1, 0, 0, 0))
        self.assertEqual(seq[2], Hits(2, 2, 2, 2))
        self.assertEqual(seq[3], Hits(3, 3, 3, 3))
        self.assertEqual(compare(Counter(seq), 2), [3, 2, 2, 2, 1, 1, 1, 0, 1, 0])
        self.assertEqual(list(through([0])), [Hits(0, 0, 0, 0)])

    def test_rollouts(self) -> None:
        """Treat matched End as an exact short output and reject a false hit."""
        runs = {rule: [8, 0] for rule in RULES}
        hits = Hits(ALL, ALL, ALL, ALL)
        verify(runs, [8, 0], hits)
        runs["joint"] = [8, 1, 0]
        with self.assertRaises(ValueError):
            verify(runs, [8, 0], hits)


class Observed(unittest.TestCase):
    """Check the writer against the tiny four-book corpus used by the parent tests."""

    w: ClassVar[Writer]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Reuse the prepared fixture. No external PG files are needed."""
        tiny.Fixture.setUpClass()
        cls.addClassCleanup(tiny.Fixture.doClassCleanups)
        cols = tiny.Fixture.c
        boundary = [(str(i), cols.table.starts[96 * i]) for i in range(4)]
        with patch(
            "ai.training.interval_end.after.evidence.training", return_value=boundary
        ):
            cls.w = Writer(Memory(cols))

    def test_objection(self) -> None:
        """An actual End is a candidate. Treat unknown and impossible contexts separately."""
        a, b, z, mark = self.w.c.table.encode(["quiet", "pond", "gate", "."])
        self.assertEqual(self.w.exact((z, mark), 0), 1)
        self.assertEqual(self.w.exact((z, mark), a), 0)
        self.assertEqual(self.w.exact((a, b), 0), 0)
        self.assertEqual(self.w.exact((mark, a), 0), -1)
        self.assertEqual(self.w.exact((b, -1), z), -1)
        self.assertEqual(self.w.step([a, b, -1]).direct, self.w.c.second[b])

    def test_first_and_later(self) -> None:
        """Every generated rule agrees with its first decision and stops at End."""
        c = self.w.c
        prior = c.table.encode(["front", "quiet", "pond", "apple", "gate", "gate", "."])
        answer = self.w.step(prior)
        self.assertEqual(answer.direct.word, 0)
        width, word = self.w.longer(prior, answer)
        self.assertGreater(width, 3)
        self.assertEqual(word, 0)
        for path in extend(self.w, prior, answer):
            self.assertEqual(path, [0])
        one = self.w.previous(prior, 2)
        self.assertIsNotNone(one)
        self.assertEqual(self.w.previous(prior[:-2], 0), one)
        self.assertEqual(self.w.previous(prior, 2), one)

    def test_raw_prompts(self) -> None:
        """Read ordinary text, including a new unknown spelling and a paragraph break."""
        end = compare_prompts(self.w, "Old\n\nfront quiet pond apple gate gate.")
        self.assertEqual(tuple(end), RULES)
        self.assertEqual(set(end.values()), {"<End>"})
        self.assertEqual(compare_prompts(self.w, " "), {})
        unknown = compare_prompts(self.w, "xunknownword")
        self.assertEqual(set(unknown.values()), {"<no witness>"})
