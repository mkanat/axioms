# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise placement, ties, rotation, and unsupported utterances offline."""

from __future__ import annotations

import unittest

from ai.training.inquiries.data import Example, Prompt, tokenize
from ai.training.inquiries.positions.live import Candidate, Contact, Reader, demo, form


def question(p: str, q: str) -> Prompt:
    """Keep the writer input to exactly two visible rows."""
    return Prompt(tokenize(p), tokenize(q))


def example(p: str, q: str, a: str) -> Example:
    """Make a demonstration without any position label."""
    return Example(question(p, q), tokenize(a))


class PositionTests(unittest.TestCase):
    """Verify effects of changing one position or one form."""

    def test_form(self) -> None:
        """Keep decimal width, case and an explicit other form."""
        self.assertEqual(
            tuple(map(form, ("Arc", "ask", "5", "23", "23456", "23456789", "?"))),
            (1, 2, 3, 4, 7, 8, 9),
        )

    def test_three_positions(self) -> None:
        """A new two-word answer has a one-word rival with exactly the same vote."""
        x = question("Ari Fox wrote Cold Lake.", "Who wrote Cold Lake?")
        with Reader(demo()) as r:
            choice = r.choice(x, trace=True)
            d = choice.replies(x.passage)
            self.assertEqual(d["combined"], ("Ari", "Fox"))
            self.assertEqual(d["signed"], ("Fox",))
            self.assertEqual(d["reflected"], ("Cold", "Lake"))
            self.assertEqual(choice.ranked[0], Candidate(0, 2, 3, 24, 4, 4, 1))
            self.assertEqual(
                choice.contacts,
                (
                    Contact(1, 2, 1, 4, 4),
                    Contact(2, 3, 2, 4, 4),
                    Contact(3, 4, 3, 4, 4),
                ),
            )
            self.assertEqual(r.rank(x), [d["combined"]])
            self.assertEqual(r.pick(x), (d["combined"], d["second"]))
            self.assertEqual(d["second"], ())
            self.assertFalse(d["frequency"])

    def test_form_threshold(self) -> None:
        """With three matching sites the threshold suppresses form support."""
        x = question("Ari Fox wrote Cold Lake.", "Who wrote Cold Lake?")
        with Reader(demo()[:3]) as r:
            self.assertEqual(r.predict(x)["form"], ())
            self.assertEqual(r.pick(x)[0], ("Fox",))
            self.assertEqual(r.choice(x).ranked[0].level, 2)

    def test_duplicate_positions(self) -> None:
        """Each appearance of an answer has its own relation to a matching word."""
        data = [example("Z z n Z", "N", "Z"), example("Z B", "B", "z")]
        x = question("J n M", "N")
        with Reader(data) as r:
            self.assertEqual(r.inventory["sites"], 2)
            self.assertEqual(r.inventory["repeated"], 1)
            self.assertEqual(r.inventory["missing"], 1)
            self.assertEqual(r.pick(x)[0], ("M",))
            self.assertEqual(r.pick(question("Z", "W")), ((), ()))
            self.assertEqual(r.predict(question("Z", "W"))["frequency"], ("Z",))
            self.assertEqual(
                r.choice(x, trace=True).contacts, (Contact(0, 1, -1, 1, 1),)
            )

    def test_shortest_then_earliest(self) -> None:
        """A tie among sites prefers one word and a second distinct answer."""
        x = question("ab b z b z c z", "z")
        with Reader([example("long phrase Z", "z", "long phrase")]) as r:
            self.assertEqual(r.pick(x), (("b",), ("c",)))
            self.assertEqual(r.choice(x).sites["combined"], (1, 2))
            self.assertGreater(r.choice(x).tied_sites, 3)
            self.assertEqual(r.pick(question("z", "z")), ((), ()))

    def test_origin(self) -> None:
        """After a question grows on the left, the End column still agrees."""
        with Reader([example("m t", "t ?", "m")]) as r:
            before = r.choice(question("m t", "t ?"), trace=True)
            after = r.choice(question("m t", "new t ?"), trace=True)
            self.assertEqual(before.contacts, (Contact(0, 1, 1, 1, 1),))
            self.assertEqual(after.contacts, (Contact(1, 1, 1, 0, 1),))
            self.assertEqual(after.replies(("m", "t"))["start"], ())

    def test_repeat(self) -> None:
        """Repeated passage occurrences can supply at most one vote per question word."""
        with Reader([example("t b t", "t", "b")]) as r:
            x = question("t y t", "t")
            self.assertEqual(r.choice(x).ranked[0].votes, 2)
            self.assertEqual(r.pick(x)[0], ("y",))
            self.assertEqual(
                r.choice(x, trace=True).contacts,
                (Contact(0, 0, -1, 1, 1), Contact(0, 2, 1, 1, 1)),
            )

    def test_prefix_support(self) -> None:
        """Inspect both ends of the 128-example cutoff, including absent answers."""
        a = example("u n", "j n ?", "u")
        b = example("n k", "j x ?", "u")
        with Reader([a] * 127 + [b]) as r:
            self.assertEqual(r.choice(a.prompt).opening, 1)
        with Reader([a] * 128 + [b]) as r:
            self.assertEqual(r.choice(a.prompt).opening, 2)
            self.assertEqual(r.choice(a.prompt).demonstrations, 128)
            self.assertEqual(r.choice(b.prompt).opening, 1)
            self.assertEqual(r.choice(question("x", "x n")).opening, 0)

    def test_rotated(self) -> None:
        """Reordering training does not affect the exact-paragraph permutation."""
        a = example("U t V", "t V", "U")
        b = example("U t V", "U t", "V")
        c = example("W z", "z", "W")
        with Reader([a, b, c]) as first, Reader([c, b, a]) as second:
            self.assertEqual(first.inventory["rotated"], 2)
            self.assertEqual(first.inventory, second.inventory)
            self.assertEqual(first.choice(a.prompt), second.choice(a.prompt))
            self.assertEqual(first.predict(a.prompt)["rotated"], ("t",))

    def test_additional_alignment(self) -> None:
        """A new alignment can place an unseen name. Repeated evidence is inert."""
        x = question("Kelm asked", "called")
        with Reader([example("Y spoke", "spoke", "Y")]) as r:
            self.assertEqual(r.predict(x)["signed"], ())
            d = r.predict(x, extra=((0, 1),))
            self.assertEqual(d["signed"], ("Kelm",))
            self.assertEqual(r.predict(x, extra=((0, 1), (0, 1))), d)
            self.assertEqual(r.predict(question("Kelm called", "called")), d)
            with self.assertRaises(ValueError):
                r.pick(x, extra=((1, 1),))

    def test_empty(self) -> None:
        """An empty paragraph and an empty archive must not invent an answer."""
        with Reader([]) as r:
            self.assertEqual(r.pick(Prompt((), ())), ((), ()))
            self.assertEqual(r.predict(question("alone", "what?"))["combined"], ())
            self.assertEqual(r.predict(question("alone", "what?"))["first"], ("alone",))
            with self.assertRaises(ValueError):
                r.rank(question("y", "k"), limit=0)

    def test_radius(self) -> None:
        """Only observed displacements up to sixteen can support placement."""
        a = example("x " + "k " * 15 + "t", "t", "x")
        b = example("x " + "k " * 16 + "t", "t", "x")
        with Reader([a]) as r:
            self.assertEqual(
                r.choice(a.prompt, trace=True).contacts, (Contact(0, 16, 16, 1, 1),)
            )
        with Reader([b]) as r:
            self.assertEqual(r.pick(b.prompt)[0], ())


if __name__ == "__main__":
    unittest.main()
