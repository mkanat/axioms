# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check repeated occupants and the exchanged order of two operations without a corpus."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.compose import Chain
from ai.training.simple.shapes.compose_score import swapped
from ai.training.simple.shapes.echo import Repetition
from ai.training.simple.shapes.family import Author, Family, Parts, Use
from ai.training.simple.shapes.observe import load, scan
from ai.training.simple.shapes.origins import Matrix, learn
from ai.training.simple.shapes.reorder import Bridges, transfers

NAMES = ("fox", "bee", "jay", "ant", "yak", "doe", "owl", "cat", "rat", "bat")
LEADS = ("he", "he", "he", "she", "she", "she")
END = "."
WHO = ("who", "makes", "clay", "pots")
OLD = ("(", "born")
TAIL = ("was", "born", "on")
NEW = ("violet", "salt")
DATE = ("9", "june", "1988")
PRE = ("is", "a", "sailor")
TEST = (*NEW, *OLD, *DATE, ")", *PRE, *WHO)


def sample(i: int) -> Parts:
    """Show both lengths, protected dates and a single invariant leading spelling."""
    name = NAMES[i]
    a = ("x" + name, name) if i % 2 else ("x" + name, "y" + name, name)
    b = (str(i + 1), "month" + name, str(101 + i))
    c = ("is", "a", "sailor") if i < 5 else ("is", "an", "artisan" + name)
    if i == 7:
        c = ("is", "a", "sculptor")
    return Parts(a, b, c)


def training_rows(folder: Path) -> list[Use]:
    """Create two direct forms, four repeat observations and separate support pages."""
    ordinary: list[tuple[str, ...]] = []
    other: list[tuple[str, ...]] = []
    use = []
    for i in range(len(NAMES)):
        a, b, c = sample(i)
        opening = LEADS[i] if i < len(LEADS) else a[-1]
        head = (*a, *OLD, *b, ")", *c)
        ordinary.append((*head, *WHO, END))
        other.append((*head, END, opening, *WHO[1:], END))
        word = opening if i < 8 else a[0]
        links = Bridges(OLD, (")",), (word, *TAIL))
        use.append(Use(i, Parts(a, b, c), links))
    for label, word in (("violet", "she"), ("dawn", "he")):
        for animal in ("bird", "dog"):
            ordinary.append((label, "is", "a", animal, END, word, "can", "talk", END))
            other.append(())
    for name, values in (("en", ordinary), ("simple", other)):
        with (folder / f"train.{name}.txt").open("w", encoding="utf-8") as out:
            for row in values:
                print(*row, file=out)
    return use


def build(folder: Path) -> Chain:
    """Exercise both discovery routines in an isolated temporary directory."""
    rows = training_rows(folder)
    scan(folder, folder)
    data = load(folder)
    # Use a tiny controlled frequent set. Every training word exceeds 1/1000
    # in this fixture, which would otherwise prevent any repeat from qualifying.
    controlled = data._replace(frequent=frozenset({"who", "he", "she", "is", "a", "."}))
    learn(folder, folder)
    repeat = Repetition(controlled, folder)
    family = Family(rows, END)
    return Chain(repeat, Author(family, Matrix(controlled, folder)))


class TestOrder(unittest.TestCase):
    """Three ordered Collections admit movement without changing their spellings."""

    def test_transfer(self) -> None:
        """Both moves preserve the middle of the original word sequence."""
        a, b, c = sample(1)
        one = (*a, *OLD, *b, ")", *c)
        first = (*a, *c)
        second = ("he", *TAIL, *b)
        two = (*first, END, *second)
        (step,) = transfers(one, first, second)
        self.assertTrue(step.complete(one, first, second))
        self.assertEqual(step.links, Bridges(OLD, (")",), ("he", *TAIL)))
        self.assertEqual(step.split(one, END), two)
        self.assertEqual(step.join(two, END), one)
        with self.assertRaises(ValueError):
            step.join((*first, END, "she", *second[1:]), END)
        with self.assertRaises(ValueError):
            step.split((*a, "x", *one[len(a) + 1 :]), END)

    def test_partial(self) -> None:
        """C can continue with different words beyond the aligned part."""
        a, b, c = sample(1)
        one = (*a, *OLD, *b, ")", *c, "today")
        first = (*a, *c, "here")
        second = ("he", *TAIL, *b)
        (step,) = transfers(one, first, second)
        self.assertFalse(step.complete(one, first, second))
        self.assertEqual(step.split(one, END), (*a, *c, "today", END, *second))


class TestChain(unittest.TestCase):
    """Hold out the newly supplied subject and the relationship between the two steps."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Use no external training files."""
        with TemporaryDirectory() as name, redirect_stdout(io.StringIO()):
            cls.policy = build(Path(name))

    def test_echo(self) -> None:
        """The left neighbor occurred only with a different occupant of the slot."""
        p = self.policy.echo
        answers = p.propose(
            TEST, {"joint": None, "across": None, "keep": None}, split=True
        )
        self.assertEqual(p.scope.anchor.mass, "(")
        self.assertEqual(p.scope.anchor.delta, -1)
        self.assertNotIn("sailor", p.scope.direct.left)
        self.assertIn("sailor", p.scope.pool.left)
        self.assertIsNone(answers["separate"])
        self.assertEqual(
            answers["shared"],
            Move(TEST.index("who"), TEST.index("who") + 1, (".", "salt")),
        )
        self.assertNotIn("salt", p.independent.vocabulary.words)

    def test_missing_occupants(self) -> None:
        """Reject another tail in the same interval and an absent old origin."""
        p = self.policy.echo
        i = TEST.index("who")
        self.assertFalse(
            p.scope.limits(TEST, Move(i, i + 1, (".", "salt", "extra")), split=True)
        )
        transformed = (*NEW, *PRE, *WHO)
        self.assertIsNone(self.policy.repeated(transformed, split=True))
        self.assertIsNotNone(self.policy.relative.split(transformed))

    def test_opening(self) -> None:
        """Signed evidence at Start discriminates after a common literal tie."""
        m = self.policy.mover
        self.assertEqual(m.family.options, {"he": 3, "she": 3})
        answers = m.split(TEST)
        for role, expected in (
            ("mode", "he"),
            ("signed", "she"),
            ("copy_last", "salt"),
        ):
            proposal = answers[role]
            if proposal is None:
                self.fail("Missing answer")
            out = proposal.apply(TEST)
            self.assertEqual(out[out.index(END) + 1], expected)
            self.assertEqual(m.family.join(out), TEST)

    def test_commutation(self) -> None:
        """Changing the order exchanges the final units when copying the same words."""
        answers = self.policy.split(TEST)
        a, b = answers["early"], answers["late"]
        if a is None or b is None:
            self.fail("Missing path")
        self.assertEqual(
            a, (*NEW, *PRE, END, "salt", *TAIL, *DATE, END, "salt", *WHO[1:])
        )
        self.assertEqual(swapped(a, END), b)
        self.assertEqual(self.policy.blind(a), {TEST})
        self.assertEqual(self.policy.blind(b), {TEST})
        self.assertIsNone(answers["unmoved"])

    def test_fixed(self) -> None:
        """The ordinal decoder can recover its own output when relative agreement fails."""
        t = (*("violet", "dawn", "salt"), *TEST[2:])
        candidates = [self.policy.split(x) for x in (TEST, t)]
        different = [y for y in candidates if y["fixed"] and y["fixed"] != y["late"]]
        self.assertEqual(len(different), 1)
        example = different[0]["fixed"]
        if example is None:
            self.fail("Absent control")
        self.assertEqual(self.policy.blind(example), set())
        self.assertEqual(len(self.policy.blind(example, fixed=True)), 1)

    def test_offset(self) -> None:
        """Verify the inverse of a word taken from an independently supplied origin."""
        x = (*NEW, *PRE, *WHO)
        y = (*NEW, *PRE, END, "salt", *WHO[1:])
        self.assertEqual(self.policy.relative.split(x), y)
        self.assertEqual(self.policy.relative.join(y), x)
        self.assertIsNone(
            self.policy.relative.join((*NEW, *PRE, END, "violet", *WHO[1:]))
        )
