# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Keep transfers, abstentions, controls and exact statement recovery distinct."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.revisions.movement.data import Pair, Pieces, Reference
from ai.training.revisions.movement.frames import END, START, Frame, Rule
from ai.training.revisions.movement.score import Row, Summary, outcome, read_choices
from ai.training.revisions.movement.write import (
    Choice,
    Writer,
    bounded,
    count,
    decide,
    eligible,
    score_pattern,
    surface,
)

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Words

REF = Reference(1, 2, 0, 0)
SOURCE = ("near", "a", "blue", "bird", "town", "today", ".")
PARTS = Pieces(("a",), ("blue", "bird"), (), ("town",), (), ("one",), ("of",), ())


def give(old: Words, new: Words) -> Pair:
    """Attach an independent source key to two synthetic rows."""
    return Pair(REF, old, new)


class Outcomes(unittest.TestCase):
    """Exercise scoring at the paragraph boundary and in its interior."""

    directory: ClassVar[Path]
    rules: ClassVar[list[Rule]]
    base: ClassVar[Path]
    writer: ClassVar[Writer]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build a deliberately tiny training inventory."""
        cls.directory = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        # A more popular movement is less certain when all eligible sources count.
        broad = Frame((), (), PARTS._replace(y=("_L",)))
        exact = Frame(("near",), (".",), PARTS)
        anchored = Frame(("near",), ("today",), PARTS)
        cls.rules = [
            Rule(broad, 8, 8, 1, 0, 1),
            Rule(exact, 3, 3, 2, 3, 1),
            Rule(anchored, 4, 4, 2, 3, 1),
        ]
        cls.base = cls.directory / "fixture.mov"
        cls.base.write_text(
            "1\t2\t0\t0\t1\t1\tnear\ttoday .\ta\tblue bird\t\tplace\t\tone\tof\t\n",
            encoding="utf-8",
        )
        cls.base.with_suffix(".rules").write_text(
            "".join(r.line() + "\n" for r in cls.rules), encoding="utf-8"
        )
        cls.base.with_suffix(".sites").write_text(
            "45\t50\t4\n6\t6\t3\n5\t5\t1\n", encoding="utf-8"
        )
        cls.base.with_suffix(".proof").write_text(
            cls.rules[0]._replace(pages=5, count=5).line() + "\n", encoding="utf-8"
        )
        cls.writer = Writer(cls.base)

    def test_surround(self) -> None:
        """Moving a whole block shifts later words with no specified final length."""
        proposal = PARTS.new
        self.assertEqual(proposal, ("one", "town", "of", "blue", "bird"))
        self.assertEqual(PARTS.facing, ("one", "blue", "town", "of", "bird"))
        self.assertEqual(PARTS.original_surround, ("a", "town", "blue", "bird"))
        self.assertEqual(PARTS.original_order, ("one", "blue", "bird", "of", "town"))
        self.assertEqual(
            bounded(SOURCE, 1, PARTS, proposal),
            (START, "near", *proposal, "today", "."),
        )

    def test_overlap(self) -> None:
        """Overlapping witnesses count twice. Repeated or preexisting results are ineligible."""
        self.assertEqual(count(surface(("w", "w", "w")), ("w", "w")), 2)
        self.assertTrue(eligible(PARTS, surface((START, *SOURCE, END)), SOURCE, 1))
        source = ("then", *SOURCE, "then", *SOURCE)
        self.assertFalse(eligible(PARTS, surface((START, *source, END)), source, 2))
        old = ("then", *SOURCE, "then", "near", *PARTS.new, "today", ".")
        self.assertFalse(eligible(PARTS, surface((START, *old, END)), old, 2))

    def test_ranks(self) -> None:
        """More witnessed pages and support as a share of exposures can disagree."""
        self.assertTrue(score_pattern(self.rules[0], SOURCE, 1))
        self.assertFalse(score_pattern(self.rules[1], SOURCE, 1))
        self.assertTrue(score_pattern(self.rules[2], SOURCE, 1))
        r = self.writer.choose(SOURCE, [0, 1, 2, 1])
        self.assertEqual(r[:4], [Choice(2, 1), Choice(0, 1), Choice(2, 1), None])
        self.assertEqual(r[-1], Choice(0, 1))
        self.assertIsNone(self.writer.choose(SOURCE, [2, 1])[-1])
        self.assertEqual(self.writer.roles.status(PARTS), "one")
        self.assertTrue(all(x is None for x in self.writer.choose(SOURCE, [])))

    def test_unseen(self) -> None:
        """Changing a new Y and only that Y changes the proposed Y."""
        row = ("near", "a", "blue", "bird", "forest", "today", ".")
        (trial,) = self.writer.available(row, [0, 1])
        self.assertEqual(trial.parts.new, ("one", "forest", "of", "blue", "bird"))
        self.assertFalse(score_pattern(self.rules[2], row, 1))
        self.assertFalse(
            score_pattern(self.rules[0], (*row[:4], "Forest", *row[5:]), 1)
        )

    def test_ledger(self) -> None:
        """Ensure that no future text can be supplied to the writing step."""
        source = self.directory / "source"
        choices = self.directory / "choices"
        ledger = self.directory / "ledger"
        source.write_text(" ".join(SOURCE) + "\n", encoding="utf-8")
        choices.write_text("0 0 1 2 1\n", encoding="ascii")
        decide(self.writer, source, choices, ledger)
        self.assertEqual(
            read_choices(ledger.read_text(encoding="ascii"), 0)["all"], Choice(2, 1)
        )
        source.write_text(
            " ".join(SOURCE) + "\t" + " ".join(PARTS.new) + "\n", encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            decide(self.writer, source, choices, ledger)

    def test_outcomes(self) -> None:
        """A local match can coincide with a whole match, a missed revision, or neither."""

        def check(pair: Pair, number: int = 2) -> tuple[bool, ...]:
            r = outcome(
                self.writer,
                Choice(number, 1),
                pair,
                surface((START, *pair.new, END)),
                {(1, PARTS)},
            )
            return r.hit, r.stayed, r.whole, r.observed, r.majority

        later = ("near", *PARTS.new, "today", ".")
        self.assertEqual(check(give(SOURCE, later)), (True, False, True, True, True))
        self.assertEqual(
            check(give(SOURCE, (*later, "after"))), (True, False, False, True, True)
        )
        self.assertEqual(check(give(SOURCE, SOURCE)), (False, True, False, True, True))
        self.assertEqual(
            check(give(SOURCE, ("new",)), 0), (False, False, False, True, False)
        )

    def test_clustered(self) -> None:
        """An exact win and loss on the same page count as one tied page."""
        values = Summary()
        for candidate in (("near", *PARTS.new, "today", "."), SOURCE):
            pair = give(SOURCE, candidate)
            r = outcome(
                self.writer, Choice(2, 1), pair, surface((START, *pair.new, END)), set()
            )
            values.add(Row(0, pair, "late", observed=False, replies={"all": r}), r)
        values.page(-1)
        self.assertEqual((values.pages, values.pages_up, values.pages_down), (1, 0, 0))
        self.assertEqual((values.sent, values.moved, values.stayed), (2, 1, 1))
        self.assertEqual((values.exact, values.copy_exact), (1, 1))
