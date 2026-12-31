# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise eligibility, support, ties and exchanged continuations without a corpus."""

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product

from ai.training.simple.reading.audit.numbers import Case
from ai.training.simple.reading.verify_construction.placements import (
    Choice,
    Example,
    Prompt,
    alignment,
    build,
    choose,
    examples,
    plan,
    strongest,
)
from ai.training.simple.reading.verify_construction.scores import Trial

SOURCE = ((-4, "cue"), (2, "x"))
PRIOR = ((-4, "cue"),)
WORDS = ("x", "y", "3")
FIRST = Example(5, WORDS, PRIOR, (SOURCE, ()), 0, None)
SECOND = FIRST._replace(row=6)
QUESTION = Prompt(PRIOR, ((7, SOURCE),))


class TestReplay(unittest.TestCase):
    """Check the replay against known answers and exhaustive small supports."""

    def test_visible(self) -> None:
        """A repeated four-digit word remains an option and leaves a gap nearby."""
        text = ("1111", "1111", "b2", "2222", "10", "3333")
        prefix = ("left", "9999", "end")
        prompt = Prompt.read(text, prefix)
        self.assertEqual(prompt.prior, ((-6, "left"), (-4, "end")))
        self.assertEqual([i for i, _ in prompt.choices], [0, 1, 3, 5])
        self.assertEqual(prompt.choices[2][1], ((-1, "b2"), (1, "10")))
        self.assertEqual(prompt, Prompt.read((*text[:3], "3333", "10", "2222"), prefix))

    def test_alignment(self) -> None:
        """All four origins must strictly prefer the same pairing in B."""
        line = ("x", "1111", "a2", "z", "2222")
        other = ("z", "0000", "a2", "x", "9999")
        self.assertIsNone(alignment(line, other, (1, 4, 1, 4)))
        apart = ("x", "1111", "2", "3", "4", "5", "a2", "z", "2222")
        self.assertIsNone(alignment(apart, other, (1, 8, 1, 4)))
        reversed_line = ("z", "2222", "2", "3", "4", "5", "b3", "x", "1111")
        self.assertEqual(alignment(apart, reversed_line, (1, 8, 1, 8)), 1)

    def test_training_cut(self) -> None:
        """Skip early or four-digit-bearing training triples independently."""
        line = ("1000", "2", "3", "2000")
        self.assertEqual(list(examples(1, line, line, Counter())), [])
        valid = ("1000", "2", "3", "4", "2000")
        (only,) = examples(1, valid, valid, Counter())
        self.assertEqual(only.words, ("2", "3", "4"))
        self.assertEqual(only.prior, ())

    def test_nearest(self) -> None:
        """Break a tie in distance by proximity to zero, preserving short digits."""
        source = ((-4, "x"), (-2, "x"), (1, "x"), (-1, "3"))
        self.assertEqual(plan(WORDS, source, "move"), (-2, "y", -1))
        self.assertEqual(plan(WORDS, source, "same_position"), ("x", "y", -1))
        self.assertEqual(plan(WORDS, source, "fixed"), WORDS)

    def test_articles(self) -> None:
        """Two observations from one article give one training witness."""
        twice = [FIRST, FIRST]
        self.assertEqual(choose(build(twice, "move"), QUESTION, "move").status, "pass")
        expected = Choice("ok", 7, 3, moved=True, text=WORDS)
        self.assertEqual(choose(build(twice, "one"), QUESTION, "one"), expected)
        table = build([FIRST, FIRST, SECOND], "move")
        self.assertEqual(choose(table, QUESTION, "move"), expected)
        self.assertEqual(choose(table, QUESTION, "no_prefix").support, 2)
        empty = QUESTION._replace(prior=())
        self.assertEqual(choose(table, empty, "need_prefix").status, "pass")

    def test_license(self) -> None:
        """A known cue alone cannot license a new spelling at a copied position."""
        table = build([FIRST, SECOND], "move")
        changed = Prompt(PRIOR, ((7, ((-4, "cue"), (2, "w"))),))
        self.assertEqual(choose(table, changed, "move").status, "pass")
        self.assertEqual(choose(table, changed, "unlicensed").text, ("w", "y", "3"))
        missing = Prompt(PRIOR, ((7, ((-4, "cue"),)),))
        self.assertEqual(choose(table, missing, "unlicensed").status, "pass")
        no_cue = Prompt(PRIOR, ((7, ((2, "w"),)),))
        self.assertEqual(choose(table, no_cue, "unlicensed").status, "pass")

    def test_tied(self) -> None:
        """Coalesce identical answers and record movement only on unanimity."""
        offset = ((-3, "x"),)
        same = FIRST._replace(row=10, sources=(offset, ()))
        only = FIRST._replace(sources=(((2, "x"),), ()))
        records = [only, only._replace(row=6), same, same._replace(row=11)]
        table = build(records, "move")
        window = (*offset, (2, "x"))
        question = Prompt((), ((7, window),))
        mixed = Choice("ok", 7, 1, moved=False, text=WORDS, mixed=True)
        self.assertEqual(choose(table, question, "move"), mixed)
        other = Prompt((), ((7, window), (20, window)))
        tie = Choice("tie", -1, 1, moved=False, text=())
        self.assertEqual(choose(table, other, "move"), tie)
        new = same._replace(words=("x", "new", "3"))
        table = build([FIRST, SECOND, new, new._replace(row=11)], "move")
        self.assertEqual(choose(table, question, "move"), tie)
        with_cue = Prompt((), ((7, (*offset, *SOURCE)),))
        self.assertEqual(
            choose(table, with_cue, "move"), Choice("ok", 7, 2, moved=True, text=WORDS)
        )

    def test_support(self) -> None:
        """Compare all subsets of three plans at three positions by direct counting."""
        for allowed, *positions in product(range(8), repeat=4):
            scores = {
                bit: sum(bool(bit & mask) for mask in positions)
                for bit in (1, 2, 4)
                if bit & allowed
            }
            best = max(scores.values(), default=0)
            winners = sum(bit for bit, n in scores.items() if n == best)
            self.assertEqual(strongest(allowed, positions), (best, winners))

    def test_exchange(self) -> None:
        """Require both the three opening words and the source-dependent ending."""
        case = Case("dev.same.1", 3, 0, 2, "1000", "2000", "3", "")
        trial = Trial(case, ("1000", "cue", "2000"), (*WORDS, "1000"))
        right = Choice("ok", 0, 3, moved=True, text=WORDS)
        self.assertEqual(trial.scores(right, set())[3:8], (1, 1, 1, 1, 1))
        self.assertEqual(trial.scores(right._replace(origin=2), set())[3:6], (0, 1, 0))
        wrong = right._replace(text=("x", "y", "4"))
        self.assertEqual(trial.scores(wrong, set())[3:6], (1, 0, 0))
