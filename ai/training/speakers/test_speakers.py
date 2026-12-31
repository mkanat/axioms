"""Check alignments and reading packets on small invented examples."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.corpus.speech.prepare import Turn

from .observe import END, ENTER, RETURN, Row, letters, windows
from .read import Item, arrange, mask, sheet
from .write import Column, Openings, Prompt, next_column, write

DAY = "2018-02-10"
DEBATE = DAY + "-lords.0001"


def sample() -> list[Row]:
    """Two incompatible free continuations attested before and after 2019."""
    rows: list[Row] = []
    for side, text in ((RETURN, "up here"), (ENTER, "down there")):
        for i in range(8):
            year = 2018 if i < 4 else 2019
            rows.append(
                Row(
                    len(rows),
                    str(year) + DEBATE[4:],
                    side + str(i),
                    side,
                    ("go", *text.split(), END),
                    text.split()[-1],
                )
            )
    return rows


class SpeakerTests(unittest.TestCase):
    """Exercise causal windows, shared support and held-speaker removal."""

    def test_patterns(self) -> None:
        """Letter substitution and later speakers cannot alter an earlier pattern."""
        self.assertEqual(letters(list("80828")), RETURN)
        self.assertEqual(letters(list("38781")), ENTER)
        seq = [
            Turn(
                i,
                DAY,
                "lords",
                DEBATE,
                c,
                str(i),
                gap=False,
                segments=1,
                words=(c.upper(),),
            )
            for i, c in enumerate("xyxzxwx")
        ]
        lags: Counter[tuple[int, bool]] = Counter()
        rows = list(windows(seq, lags))
        self.assertEqual([r.pattern for r in rows], [RETURN, ENTER, RETURN])
        self.assertEqual(rows[0], next(windows(seq[:5])))
        self.assertEqual(lags[(2, True)], 3)
        self.assertEqual(rows[0].words, ("x", END))
        for interruption in (
            seq[3]._replace(gap=True),
            seq[3]._replace(speaker="-"),
            seq[3]._replace(debate="elsewhere"),
        ):
            self.assertEqual(list(windows([*seq[:3], interruption, *seq[4:]])), [])

    def test_omit(self) -> None:
        """Check lexical ties, support after exclusion and identity fallback."""
        rows = sample()
        outsider = "held"
        extra = rows[0]._replace(person=outsider)
        column = Column([*rows, extra, extra], 1)
        self.assertEqual(column.best(""), "up")
        self.assertEqual(column.best(outsider), "down")
        self.assertEqual(column.count("up", outsider), (8, 16))
        opts = next_column(
            [*rows, extra, extra], [Prompt(outsider, ("go",))], controls=True
        )[0]
        self.assertEqual((opts.direct, opts.personal), ("down", "up"))
        self.assertTrue(opts.repeats)
        # The prompt speaker is the fourth person on one side. Removing
        # that identity leaves the shared column but forces common fallback.
        thin = next_column([*rows[:4], *rows[8:]], [Prompt(rows[0].person, ("go",))])[0]
        self.assertEqual(
            (thin.width, thin.returning, thin.entering), (1, "down", "down")
        )

    def test_origin_shift(self) -> None:
        """Each method advances from what it actually wrote and stops at End."""
        result = write(sample(), [Prompt("new", ("go",))], [RETURN], [ENTER])[0]
        self.assertEqual(result.direct, ("down", "there", END))
        self.assertEqual(result.ordered, ("up", "here", END))
        self.assertEqual(result.inferred, result.direct)
        opts = next_column(sample(), [Prompt("new", ("away",))])[0]
        self.assertEqual(opts.width, 0)
        with self.assertRaisesRegex(ValueError, "few speakers"):
            next_column(sample()[:7], [Prompt("new", ("go",))])

    def test_vote(self) -> None:
        """An earlier opening can pick a side, but the owner's own evidence cannot."""
        phrase = ("more", "or", "less", "this", "is", "it")
        rows = [
            r._replace(words=(*(phrase if r.pattern == RETURN else phrase[::-1]), END))
            for r in sample()
        ] * 3
        language = Openings(rows)
        self.assertEqual(language.infer(phrase, "new"), RETURN)
        self.assertEqual(language.infer(phrase[::-1], "new"), ENTER)
        self.assertEqual(language.infer(("unknown",) * 6, "new"), "")
        one = Openings([r._replace(person="held") for r in rows])
        self.assertEqual(one.infer(phrase, "held"), "")

    def test_sheets(self) -> None:
        """A reader cannot see two variants of a case or their hidden methods."""
        self.assertEqual(mask(("why", "?", "now", "?")), "why . now")
        cases = [
            [Item(i, c, "text") for c in ("pooled", "ordered", "actual")]
            for i in range(8)
        ]
        result = arrange(cases, "b")
        self.assertEqual(len(result), 8)
        for items in result.values():
            self.assertEqual(len(items), 6)
            self.assertEqual(len({x.case for x in items}), 6)
            self.assertNotIn("ordered", sheet(items))
        self.assertCountEqual(
            [x for packet in result.values() for x in packet],
            [x for group in cases for x in group] * 2,
        )
