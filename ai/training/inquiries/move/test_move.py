# ruff: file-ignore[pytest-unittest-assertion]
"""Position, reversal, occurrence and boundary tests with invented examples."""

from __future__ import annotations

import unittest
from itertools import permutations

from ai.training.inquiries.data import Example, Prompt, tokenize
from ai.training.inquiries.move.live import DEMO, NEW, Writer, read_line


def prompt(p: str, q: str) -> Prompt:
    """Use corpus tokenization even in the small tests."""
    return Prompt(tokenize(p), tokenize(q))


def example(p: str, q: str, a: str) -> Example:
    """Observe three visible rows, without a position label."""
    return Example(prompt(p, q), tokenize(a))


class Locations(unittest.TestCase):
    """Check the physical arrangement of three disjoint Collections."""

    def test_demo(self) -> None:
        """A longer second Collection can take the place of a shorter one."""
        with Writer([DEMO]) as w:
            report = w.inspect(NEW)
        self.assertEqual(report, read_line(report.as_line()))
        x = report.choices["cross"]
        self.assertEqual(x.words(NEW.passage), ("Perry", "Fox"))
        self.assertTrue(x.reversed)
        self.assertEqual((x.old_bw, x.bw), (4, 5))
        self.assertNotIn("same", report.choices)
        self.assertNotIn("flipped", report.choices)
        self.assertNotIn("literal", report.choices)
        self.assertEqual((x.side, x.matched, x.edges), (2, 8, 2))

    def test_every_order(self) -> None:
        """Both changes of direction work on either side and between."""
        for order in permutations(("a", "b", "f")):
            p = " ".join(order)
            q = "first a plus b ?"
            new = p.replace("a", "cats").replace("b", "cold milk").replace("f", "blue")
            t = prompt(new, "first cats plus cold milk ?")
            with Writer([example(p, q, "f")]) as w:
                answers = w.choices(t)
            swapped = order.index("b") < order.index("a")
            self.assertEqual(answers["cross"], ("blue",))
            self.assertEqual(answers["changed" if swapped else "same"], ("blue",))
            self.assertEqual(answers["same" if swapped else "changed"], ())
            self.assertEqual(answers["flipped"], ())

    def test_edges(self) -> None:
        """A shift beyond the first or last word must abstain."""
        with Writer([example("F A B", "A o B", "F")]) as w:
            a = w.choices(prompt("w x y", "x o y"))
            self.assertEqual(a["cross"], ("w",))
            self.assertEqual(a["before"], ())
            self.assertEqual(a["after"], ("x",))
            self.assertEqual(w.predict(prompt("x y", "x o y")), ())

    def test_interval(self) -> None:
        """Only releasing the width allows this larger gap."""
        with Writer([example("A d F e B", "A o B", "F")]) as w:
            r = w.choices(prompt("z d x y e k", "z o k"))
        self.assertEqual(r["cross"], ())
        self.assertEqual(r["stretch"], ("x", "y"))

    def test_ambiguous(self) -> None:
        """Both placements of the same spelling must be considered."""
        e = example("F A B F", "A o B", "F")
        with Writer([e, e, e]) as w:
            self.assertEqual(w.facts.multiple, 3)
            self.assertEqual(w.facts.sites, 6)
            r = w.inspect(prompt("a x y b", "x o y"))
        x = r.choices["cross"]
        self.assertEqual((x.start, x.ties, x.passages), (0, 2, 1))

    def test_same_folded_answer(self) -> None:
        """The spelling in the visible paragraph supplies the output case."""
        with Writer([example("F A B", "a o b", "f")]) as w:
            self.assertEqual(w.predict(prompt("Arch X Y", "x o y")), ("Arch",))
            self.assertEqual(w.predict(prompt("a X X", "x o x")), ())
            self.assertEqual(w.predict(prompt("Arch X Y", "x y")), ())

    def test_length(self) -> None:
        """The twelve-position budget is inclusive and concerns only the gaps."""
        for n in (12, 13):
            p = "a " + "z " * n + "b f"
            with Writer([example(p, "a o b", "f")]) as w:
                self.assertEqual(w.facts.sites, int(n == 12))
                self.assertEqual(
                    w.predict(prompt(p, "a o b")), ("f",) if n == 12 else ()
                )

    def test_reversal(self) -> None:
        """Reverse both unequal gaps and their words along with the passage."""
        with Writer([example("a u b v x f", "a o b", "f")]) as w:
            r = w.inspect(prompt("s x v k u h", "h o k"))
        x = r.choices["mirror"]
        self.assertEqual((x.start, x.unmatched, x.edges), (0, 0, 2))
        self.assertNotIn("cross", r.choices)

    def test_direction(self) -> None:
        """Holding question words fixed, order can force a different placement."""
        ex = [example("f a b d", "a o b", "f"), example("d b a f", "a o b", "f")]
        with Writer(ex) as w:
            q = prompt("east c m west", "c o m")
            t = prompt("east c m west", "m o c")
            for writer in ("cross", "balanced", "unique", "last", "unique_last"):
                self.assertEqual(w.choices(q)[writer], ("east",))
                self.assertEqual(w.choices(t)[writer], ("west",))
            self.assertEqual(w.choices(q)["flipped"], ("west",))
            self.assertEqual(w.choices(t)["flipped"], ("east",))
            self.assertEqual(w.inspect(t).counts.unique, 1)

    def test_rotation(self) -> None:
        """A second question on the same passage supplies the scrambled answer."""
        ex = [example("f a b d", "a o b", "f"), example("f a b d", "none", "d")]
        with Writer(ex) as w:
            r = w.choices(prompt("e c m w", "c o m"))
            self.assertEqual(w.facts.shifted, 2)
            self.assertEqual(r["cross"], ("e",))
            self.assertEqual(r["shuffle"], ("w",))

    def test_empty(self) -> None:
        """A missing answer row is never silently tagged with a position."""
        with Writer([example("f a b", "a o b", "never")]) as w:
            self.assertEqual(w.facts.absent, 1)
            self.assertEqual(w.predict(NEW), ())
        with Writer([]) as w:
            self.assertFalse(any(w.choices(NEW).values()))
