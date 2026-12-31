"""Check the pairing constraints, changed intervals and reciprocal controls."""

# ruff: file-ignore[pytest-unittest-assertion]  # Run with the standard library.

from __future__ import annotations

import itertools
import unittest
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO

from ai.training.linked.measure import (
    END,
    START,
    Reader,
    align,
    chunks,
    compare,
    frame,
    intervals,
    observe,
    partition,
    product,
    required,
    spelling,
)
from ai.training.linked.questions import (
    Bank,
    Row,
    Trial,
    crossed,
    distinct,
    holes,
    permitted,
    residue,
    shape,
)
from ai.training.linked.reciprocal import Transfer, suggest
from ai.training.linked.run import assignments, credit, needed, screen


def row(text: str, uid: int) -> Row:
    """Make a tiny utterance with a fake owner and component."""
    return Row(tuple(text.split()), "owner", uid)


class Questions(unittest.TestCase):
    """Every explicit word alignment is invariant under the wrong assignment."""

    def test_repeated(self) -> None:
        """Both occurrences of the repeated Mass must match in the same positions."""
        a = ("one", "fish", "two", "fish", ".")
        b = ("red", "fish", "blue", "fish", ".")
        c = ("big", "fish", "small", "fish", ".")
        self.assertEqual(holes(a, b), ("", "fish", "", "fish", "."))
        self.assertTrue(permitted(a, b, c))
        self.assertEqual(shape(b), shape(c))
        self.assertFalse(permitted(a, b, ("big", "fish", "fish", "small", ".")))
        self.assertFalse(permitted(a, b, ("red", "fish", "small", "fish", ".")))
        self.assertFalse(permitted(a, b, ("big", "fish", "big", "fish", ".")))
        self.assertFalse(permitted(a, b, ("big", "fish", "one", "fish", ".")))
        self.assertFalse(permitted(a, b, ("big", "fish", "small", "fish", "?")))

    def test_mutual(self) -> None:
        """No special disjoint-word requirement picks out the answer among ten."""
        a = ("run", "away")
        options = (("jog", "quickly"), ("jog", "now"), ("stay", "now"))
        for x, y in itertools.permutations(options, 2):
            self.assertTrue(permitted(a, x, y, separate=False))
        self.assertFalse(permitted(a, options[0], options[1]))

    def test_crossed(self) -> None:
        """Hand-check one true and one false pairing with equal literal matches."""
        table = {
            1: row("a rabbit ran .", 1),
            2: row("a hare ran .", 1),
            3: row("a boy ran .", 3),
            4: row("a lad ran .", 3),
        }
        bank = Bank.index(table, Counter())
        self.assertEqual(set(bank.alternatives(1, 2, separate=True)), {3, 4})
        (t,) = crossed(table, [(1, 2), (3, 4)], 0)
        t.check(table)
        self.assertEqual(t.groups(table), {1, 3})
        targets = needed(table, [t])
        book = Reader(
            *observe(
                [
                    "the rabbit hopped",
                    "the hare hopped",
                    "my boy smiled",
                    "my lad smiled",
                ],
                targets,
            )
        )
        correct = credit(assignments(table, t, book.one))
        self.assertEqual(correct["mass"], Fraction(1, 2))
        self.assertEqual(correct["pieces"], 1)
        wrong = Trial("crossed", t.prompts, t.answers[::-1])
        self.assertEqual(credit(assignments(table, wrong, book.one))["pieces"], 0)

    def test_letter_filter(self) -> None:
        """No common two-letter prefix or suffix or apostrophe in altered words."""
        self.assertTrue(distinct(("cats", "run"), ("dogs", "run")))
        self.assertFalse(distinct(("start",), ("star",)))
        self.assertFalse(distinct(("start",), ("part",)))
        self.assertFalse(distinct(("isn't",), ("no",)))

    def test_screen(self) -> None:
        """Use both sides of a single interval, allowing different widths."""
        table = {1: row("my horse stood .", 1), 2: row("a horse stood .", 1)}
        trials = [Trial("x", (1,), (2,))]
        lines = ["your horse stood .", "a cat sat .", "a dog .", "his dog sat !"]
        with redirect_stdout(StringIO()):
            self.assertEqual(list(screen(lines, table, trials)), ["his dog sat !"])


class Measurements(unittest.TestCase):
    """Signed observations and interval alignments have independently known answers."""

    def test_coordinates(self) -> None:
        """Other occupants count toward a frame's width without becoming queries."""
        data = ["a b .", "a c .", "a b .", "b .", "x b"]
        records, vocab = observe(data, {("b",), ("a", "b")})
        word = records[("b",)]
        self.assertEqual(word.frequency, 4)
        self.assertEqual(
            word.contexts,
            {
                frame(vocab["a"], vocab["."]),
                frame(START, vocab["."]),
                frame(vocab["x"], END),
            },
        )
        self.assertEqual(word.narrow, {frame(vocab["a"], vocab["."])})
        self.assertEqual(records[("a", "b")].contexts, {frame(START, vocab["."])})

    def test_independent(self) -> None:
        """Neither opposite side nor separately observed pairs imply a joint frame."""
        records, _ = observe(["l a r", "x a y", "l b y", "x b r"], {("a",), ("b",)})
        a, b = records[("a",)], records[("b",)]
        self.assertEqual(product(a, b), 1)
        self.assertEqual(compare(a, b)["both"], 0)
        self.assertEqual(compare(a, b)["signed"], 1)
        self.assertEqual(compare(a, b)["mirror"], 0)

    def test_intervals(self) -> None:
        """A shared Mass breaks a changed Collection even when skipped."""
        a = ("a", "red", "fox", "ran", "fast", ".")
        b = ("a", "wolf", "ran", "rapidly", ".")
        self.assertEqual(residue(a, b), ("red", "fox", "fast"))
        self.assertEqual(intervals(a, b), (("red", "fox"), ("fast",)))
        self.assertEqual(
            list(chunks(a, b)), [(("red",),), (("red", "fox"), ("fox",)), (("fast",),)]
        )
        self.assertNotIn(("fox", "fast"), set(required(a, b)))

    def test_order(self) -> None:
        """Exhaust all increasing matchings of two short rows."""
        x, y = ("a", "b", "c"), ("r", "q", "p", "s")
        points = {
            ("b", "q"): Fraction(1, 3),
            ("a", "s"): Fraction(1),
            ("c", "s"): Fraction(3, 4),
            ("a", "q"): Fraction(2, 3),
        }
        best = max(
            sum(points.get(pair, 0) for pair in zip(u, v, strict=True))
            for k in range(4)
            for u in itertools.combinations(x, k)
            for v in itertools.combinations(y, k)
        )
        self.assertEqual(align(x, y, lambda a, b: points.get((a, b), Fraction())), best)
        self.assertEqual(spelling(("ab",), ("acb",)), Fraction(2, 3))

    def test_partition(self) -> None:
        """Two multiword choices can cross, with each Collection kept intact."""
        a, b = ("p", "q", "r"), ("x", "y", "z")
        pairs = {(("p", "q"), ("y", "z")), (("r",), ("x",))}
        self.assertEqual(partition(a, b, lambda u, v: Fraction((u, v) in pairs)), 2)
        self.assertEqual(
            partition(a, b, lambda u, v: Fraction((u, v) in pairs), reverse=True), 3
        )

    def test_links(self) -> None:
        """A tie is insufficient for a unique partner."""
        source = ["l a r", "l b r", "p a q", "p b q"]
        pairs, _ = suggest(source)
        self.assertIn(("a", "b"), pairs)
        ties, _ = suggest([*source, "l c r", "p c q"])
        self.assertNotIn(("a", "b"), ties)

    def test_borrowing(self) -> None:
        """A merged overlap counts once and only the new cell is borrowed."""
        records, words = observe(
            ["a x end", "b y end", "c x end", "c y end"], {("x",), ("y",)}
        )
        aliases = {words["b"]: words["a"]}
        ratios = Transfer.from_text(records, aliases, {}).comparison("x", "y")
        self.assertEqual(ratios["literal"], Fraction(1, 3))
        self.assertEqual(ratios["extra_pair"], Fraction(1, 3))
        self.assertEqual(ratios["plus_pair"], Fraction(2, 3))
        self.assertEqual(ratios["pair"], 1)
        self.assertEqual(ratios["extra_shuffled"], 0)
