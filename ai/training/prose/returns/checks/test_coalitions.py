# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise vote mergers, fallback, order sensitivity and different denominators."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.returns.checks.coalitions import (
    Author,
    Difference,
    Scorer,
    Vote,
    decode,
    merging,
    transitions,
)
from ai.training.prose.returns.checks.grouping import METHODS, choose, option
from ai.training.prose.returns.checks.reverse import Sensitivity
from ai.training.prose.returns.checks.test_checks import item, numbers
from ai.training.prose.returns.checks.trace import pattern

if TYPE_CHECKING:
    from ai.training.prose.returns.checks.direct import Ballot, Words


def panel(votes: list[Ballot], prompt: Words) -> Words:
    """Make a complete binary-format panel using only the Python counter."""
    record = []
    extra = ()
    for mode in METHODS:
        decision, late = choose(
            [option(v, prompt, mode) for v in votes], mode, columns=False
        )
        record.extend(decision)
        if mode == "literal":
            extra = late
    return (*record, *extra)


def mixed() -> list[Ballot]:
    """Give the literal answer three votes and the alternative two of each kind."""
    return [item(k, -1, 8) for k in range(1, 4)] + [
        item(4, -1, 7),
        item(5, -1, 7),
        item(6, 0, 19),
        item(7, 0, 20),
    ]


class GroupChanges(unittest.TestCase):
    """Test the structural facts implied by coarsening the whole ballot."""

    def test_mixed(self) -> None:
        """A strict spelling win can change with order solely through fallback."""
        f = panel(mixed(), (7,))
        r = panel(mixed()[::-1], (7,))
        original, a = decode(f)
        reverse, b = decode(r)
        self.assertEqual(a["written"][0], 8)
        self.assertEqual(b["written"][0], 7)
        self.assertEqual(a["raw_written"], b["raw_written"])
        self.assertEqual(a["any"], b["any"])
        self.assertEqual(
            [label for label, _, _ in transitions(original, a)],
            ["unmarked_first_strict"],
        )
        self.assertEqual(
            [label for label, _, _ in transitions(reverse, b)],
            ["marked_first_strict", "gate_written_different"],
        )

    def test_impossible(self) -> None:
        """Reject an unmarked whole winner after only merging transferred keys."""
        a = Vote(0, (1,))
        with self.assertRaisesRegex(ValueError, "wholly literal"):
            merging(a, Vote(0, (2,)), positions=False)
        with self.assertRaisesRegex(ValueError, "cannot mix"):
            merging(a, Vote(3, (2,)), positions=True)
        self.assertEqual(
            merging(a, Vote(131, (2,)), positions=True), "positions_strict"
        )

    def test_different_extents(self) -> None:
        """Two marked votes agree in writing even though only one moved the second word."""
        a = item(2, 0, 19)
        b = a._replace(pair=a.pair._replace(origin=3, w=2), key=(-1, -2, 0, 0, 0, 0))
        a = a._replace(key=(-1, 8, 0, 0, 0, 0))
        x = (7, 8)
        original, answers = decode(panel([item(1, -1, 6), a, b], x))
        self.assertEqual(answers["raw_mass"][0], 6)
        self.assertEqual(answers["raw_written"][:2], x)
        self.assertEqual(pattern(option(a, x, "written"), "written"), "X.----")
        self.assertEqual(pattern(option(b, x, "written"), "written"), "XX----")
        self.assertEqual(next(transitions(original, answers))[0], "boundaries_tie")

    def test_strict(self) -> None:
        """A strict whole spelling decision survives a complete reversal."""
        s = Sensitivity()
        r = Author(0, 0, 7, (7, 8, 9, 10, 11, 12), fresh=False, clear=True)
        f = panel(mixed(), (7,))
        b = panel(mixed()[::-1], (7,))
        s.observe(r, f, b)
        self.assertEqual(s.signs[("gated", 0, 0)], 1)
        with self.assertRaisesRegex(ValueError, "Strict winner"):
            s.observe(r, f, (*b[:30], 3, *b[31:]))


class Scoring(unittest.TestCase):
    """Use the exact last eligible cut and the first difference within a page."""

    def test_lengths(self) -> None:
        """Require six real positions after a one-word prompt."""
        with TemporaryDirectory() as directory:
            top = Path(directory) / "prose"
            dev = top / "dev"
            overlap = top / "overlap"
            dev.mkdir(parents=True)
            overlap.mkdir()
            numbers(dev / "pages", [0])
            numbers(dev / "starts", [2, 10])
            numbers(dev / "text", [0, 0, 1, 2, 3, 4, 5, 6, 7, 0])
            numbers(overlap / "dev.six", [0] + [0xFFFFFFFF] * 6)
            numbers(overlap / "dev.rows", [0, 0])
            s = Scorer(Path(directory), "dev")
            self.assertEqual(s.author(0, 0, 2, 7).six, (2, 3, 4, 5, 6, 7))
            self.assertEqual(s.author(1, 0, 2, 7).six, ())
            self.assertEqual(s.author(6, 0, 2, 7).first, 0)
            with self.assertRaisesRegex(ValueError, "Exposure cutoff"):
                s.author(1, 0, 2, 8)

    def test_page_membership(self) -> None:
        """A first change too late for six words excludes later switches on the page."""
        r = Author(11, 2, 0, (), fresh=False, clear=True)
        a = (1, 2, 3, 4, 5, 6)
        b = (1, 2, 3, 4, 5, 7)
        d = Difference()
        d.add(r, a, b)
        d.add(r._replace(request=14, six=b, first=1, fresh=True), a, b)
        self.assertEqual(d.result(), (0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0))
        self.assertEqual(d.earliest, {"gain": 14, "new_gain": 14})
