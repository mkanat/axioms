# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Synthetic writing trials for temporary placements and their strict controls."""

from __future__ import annotations

import unittest
from itertools import product
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.ahead.check import Record
from ai.training.prose.free.echo.verify.ahead.issue import encode, reachable
from ai.training.prose.free.echo.verify.ahead.preceding import first
from ai.training.prose.free.echo.verify.ahead.report import change, outcome
from ai.training.prose.free.echo.verify.ahead.write import TAGS, Session
from ai.training.prose.free.echo.verify.offers import Offer
from ai.training.prose.free.echo.verify.paths.run import Draft
from ai.training.prose.free.metrics import Result

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.offers import Rows, Words


A = (1, 2, 3, 4, 5, 6)
B = (7, 8, 9, 10, 11, 12)
C = (13, 14, 15, 16, 17, 18)
D = (19, 20, 21, 22, 23, 24)
E = (25, 26, 27, 28, 29, 30)
F = (31, 32, 33, 34, 35, 36)
END = (0,)


def exercise(data: dict[Words, Rows]) -> tuple[Record, dict[str, Draft]]:
    """Run in reverse order, checking the whole tree and all event indices."""

    def get(words: Words) -> tuple[Offer, ...]:
        return tuple(Offer("x", i, v) for i, v in enumerate(data.get(words, (END,))))

    s = Session(get)
    drafts = {}
    actions = {}
    for tag in reversed(TAGS):
        d, log = s.write(tag)
        actions[tag] = [encode(s, d, a) for a in log]
        drafts[tag] = d
    states = {k: tuple(item.offer.reply for item in seq) for k, seq in s.cache.items()}
    rec = Record(1, states, actions)
    for tag, d in drafts.items():
        if rec.replay(tag) != Result(d.words, d.stop):
            raise ValueError(("Independent replay", tag))
    reachable(s, drafts)
    return rec, drafts


class AheadTests(unittest.TestCase):
    """Exercise causation, terminal protection and the timing of choices."""

    def test_only_future(self) -> None:
        """Move one step earlier only when a later ordinary choice would repeat."""
        rec, d = exercise({(): (A,), A: (B, C), A + B: (A,), A + C: (D,)})
        self.assertEqual(d["combined6"].words, A + B + A)
        self.assertEqual(d["never"].words, A + B + A)
        self.assertEqual(d["ahead"].words, A + C + D)
        self.assertEqual(d["length"].words, A + B + A)
        self.assertEqual(rec.choices["ahead"][1].start, 6)
        rec.choices["ahead"][1] = rec.choices["ahead"][1]._replace(warned=0)
        with self.assertRaises(ValueError):
            rec.replay("ahead")

    def test_current_protection(self) -> None:
        """An End coming just after a repeat differs from an immediate End."""
        same = (1,) * 6
        _, d = exercise({(): (same,), same: ((1, 0), B)})
        self.assertEqual(d["ahead"], Draft("End", (*same, 1)))
        self.assertEqual(d["strict"], Draft("End", same + B))
        self.assertEqual(d["never"], d["strict"])
        self.assertEqual(d["hold"], d["ahead"])

    def test_next_end(self) -> None:
        """Committing the second choice can pass over an available End."""
        rec, d = exercise({(): (A,), A: (B, C), A + B: (A, END), A + C: (END, D)})
        self.assertEqual(d["never"].words, A + B)
        self.assertEqual(d["repetition"].words, A + B)
        self.assertEqual(d["ahead"].words, A + C)
        self.assertEqual(d["commit"].words, A + C + D)
        self.assertEqual(rec.choices["commit"][1].next_index, 1)
        self.assertEqual(rec.choices["commit"][2].start, 18)

    def test_destination(self) -> None:
        """Require actual freedom from repetition when testing alternate positions."""
        _, d = exercise({(): (A,), A: (B, C, D), A + B: (A,), A + C: (A,), A + D: (E,)})
        self.assertEqual(d["same_trigger"].words, A + C + A)
        self.assertEqual(d["ahead"].words, A + D + E)

    def test_length(self) -> None:
        """A length-only change can alter a passage containing no repetition."""
        _, d = exercise({(): (A,), A: (B, C), A + C: (D,)})
        self.assertEqual(d["ahead"].words, A + B)
        self.assertEqual(d["length"].words, A + C + D)

    def test_direct(self) -> None:
        """Protect the first six and do not advance past the last block."""
        rec, d = exercise({(): (A, B), A: (A,)})
        self.assertEqual(d["ahead"].words, A + A)
        self.assertNotIn(B, rec.states)
        rec, d = exercise(
            {
                (): (A,),
                A: (B,),
                A + B: (C,),
                A + B + C: (D,),
                A + B + C + D: (E,),
                A + B + C + D + E: (F,),
            }
        )
        self.assertEqual(d["ahead"], Draft("limit", tuple(range(1, 37))))
        self.assertNotIn(d["ahead"].words, rec.states)

    def test_cross(self) -> None:
        """Cross two choices of destination with immediate repeat, silence and End."""
        replies = (
            (A,),
            (D,),
            (END,),
            ((),),
            (A, D),
            (A, END),
            (D, END),
            (A, C, D),
            (A, B, C),
        )
        for old, new in product(replies, repeat=2):
            with self.subTest(old=old, new=new):
                exercise({(): (A,), A: (B, C), A + B: old, A + C: new})

    def test_preceding(self) -> None:
        """Require a different current answer when only the first destination repeats."""
        rec, d = exercise(
            {(): (A,), A: (B, C, D), A + B: (A,), A + C: (A,), A + D: (E,)}
        )
        h, stats = first(rec, Result(d["combined6"].words, "End"))
        self.assertEqual(h, 12)
        self.assertEqual(stats["warn"], 1)
        self.assertEqual(stats["length_also"], 0)
        self.assertEqual(stats["different_current"], 1)
        self.assertEqual(stats["clean_full_next"], 1)
        rec, d = exercise({(): (A,), A: (B, C), A + B: (A,), A + C: (A,)})
        _, stats = first(rec, Result(d["combined6"].words, "End"))
        self.assertEqual(stats["only_repeating_full"], 1)
        self.assertEqual(stats["clean_full_next"], 0)
        rec, d = exercise({(): (A,), A: (A,)})
        _, stats = first(rec, Result(d["combined6"].words, "End"))
        self.assertEqual(stats["eligible"], 0)

    def test_scores(self) -> None:
        """Separate an exact short agreement from long-term avoidance of a repeat."""
        original = Result(A + B + A, "End")
        early = Result(A + B, "End")
        goal = Result(A + B, "End")
        values = outcome(goal, original, early)
        self.assertEqual((values["finish"], values["long"], values["exact"]), (1, 0, 1))
        self.assertEqual((values["real24"], values["through24"]), (0, 1))
        first = change(original, early, goal)
        self.assertEqual((first["old_step_correct"], first["new_step_correct"]), (0, 1))
        self.assertEqual((first["old_word_correct"], first["new_word_correct"]), (0, 1))
        self.assertEqual(
            change(original, early, Result(D, "End"))["prior_word_wrong"], 1
        )
