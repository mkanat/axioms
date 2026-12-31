# ruff: file-ignore[pytest-unittest-assertion]
"""Recount candidate positions from the original definition, then exercise the gates."""

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product
from typing import TYPE_CHECKING

from ai.training.inquiries.data import Prompt, tokenize
from ai.training.inquiries.silence.gates import METHODS, Gate
from ai.training.inquiries.silence.learn import retained, rotate
from ai.training.inquiries.silence.rows import Columns, Rows, Variants

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words


def enumerate_sites(prompt: Prompt, i: int) -> tuple[Columns, Variants]:
    """Try each left and right origin directly at each possible center."""
    p, q = prompt
    left = set()
    right = set()
    adjacent = set()
    far = set()
    mirror = set()
    unsigned = set()
    bag = False
    og = [
        (u - i, t)
        for u, w in enumerate(q)
        if 1 <= abs(u - i) <= 3
        for t, v in enumerate(p)
        if w == v
    ]
    from_left = [(s, t) for s, t in og if s < 0]
    from_right = [(s, t) for s, t in og if s > 0]
    for j in range(len(p)):
        if any(t - j == s for s, t in from_left):
            left.add(j)
        if any(t - j == s for s, t in from_right):
            right.add(j)
        for (a, u), (b, v) in product(from_left, from_right):
            if u == v:
                continue
            bag = True
            if abs(u - j) == abs(a) and abs(v - j) == abs(b):
                unsigned.add(j)
            if u - j == -a and v - j == -b:
                mirror.add(j)
            if u - j == a and v - j == b:
                if a == -1 and b == 1:
                    adjacent.add(j)
                if a <= -2 and b >= 2:
                    far.add(j)
    return Columns(left, right, left & right), Variants(
        bag, adjacent, far, mirror, unsigned
    )


def prompt(p: str, q: str) -> Prompt:
    """Use the shared spelling rules on the small examples."""
    return Prompt(tokenize(p), tokenize(q))


def strings(limit: int) -> list[Words]:
    """Enumerate small strings including repeated spellings."""
    return [seq for n in range(1, limit + 1) for seq in product(("a", "b"), repeat=n)]


class Positions(unittest.TestCase):
    """Check exact displacement, multiple possible occurrences and fresh words."""

    def test_exhaustive(self) -> None:
        """Check complete sets on every binary passage and question through five."""
        for p, q in product(strings(5), repeat=2):
            rows = Rows(Prompt(p, q))
            for i in range(len(q)):
                self.assertEqual(
                    (rows.sides(i), rows.variants(i)),
                    enumerate_sites(Prompt(p, q), i),
                    (p, q, i),
                )

    def test_limit(self) -> None:
        """Preserve the radius and the distinction between more distant origins."""
        q = "a bb cc x dd ee f"
        a = Rows(prompt("g a h i y j k f", q))
        self.assertEqual(a.sides(3).common, {4})
        self.assertEqual(a.variants(3).without_one, {4})
        self.assertEqual(a.variants(3).adjacent, set())
        b = Rows(prompt("a h i j y k l m f", "a A bb cc x dd ee f z"))
        self.assertEqual(b.sides(4).common, set())

    def test_union(self) -> None:
        """Disjoint left and right placements cannot support one common place."""
        s = Rows(prompt("a x r s x b t a z b", "a x b"))
        self.assertEqual(s.sides(1), Columns({1, 8}, {4, 8}, {8}))
        self.assertEqual(s.positions("x"), {1, 4})

    def test_signed(self) -> None:
        """Do not use a single occurrence as both flanks for unsigned positions."""
        variants = Rows(prompt("a b", "a x a")).variants(1)
        self.assertFalse(variants.bag)
        self.assertEqual(variants.unsigned, set())
        variants = Rows(prompt("b x a", "a x b")).variants(1)
        self.assertEqual(variants.mirror, {1})
        self.assertEqual(variants.unsigned, {1})
        self.assertEqual(variants.adjacent, set())

    def test_case(self) -> None:
        """Casefold may change a token's letters without changing its position."""
        a = Rows(prompt("SS ! Name", "ß y name"))
        self.assertEqual(a.sides(1).common, {1})
        self.assertEqual(a.positions("ss"), {0})


class Evidence(unittest.TestCase):
    """Check the training counts, including the difference between a page and a use."""

    def test_majority(self) -> None:
        """A tie and a single observation both fail the retention check."""
        n = Counter(a=3, b=2, c=2, d=1, e=2)
        y = Counter(a=2, b=1, c=2, d=1)
        self.assertEqual(retained(n, y), {"a", "c"})
        self.assertEqual(rotate(n, retained(n, y)), {"a", "b"})
        self.assertEqual(rotate(n, frozenset({"b"})), {"e"})

    def test_repeat(self) -> None:
        """Never count two questions about the same folded passage twice."""
        a = prompt("a X b x", "a X b")
        b = prompt("a x b x", "a x x b")
        c = prompt("g x t", "g x t")
        d = prompt("a z b", "a x b")
        train = [a, b, a, c, d]
        inv = Gate.fit(train).record
        self.assertEqual(inv, Gate.fit(reversed(train)).record)
        self.assertEqual(inv.exposure["x"], 3)
        self.assertEqual(inv.present["x"], 2)
        self.assertEqual(inv.eligible["x"], 3)
        self.assertEqual(inv.shared["x"], 2)
        self.assertEqual(inv.alternate[("x", "z")], 1)
        self.assertIn("x", inv.local)
        self.assertIn("x", inv.keep)

    def test_absence(self) -> None:
        """Check every spelling and authorize the alternative only at two passages."""
        fixed = [
            prompt("a x b", "a x b"),
            prompt("g x t", "g x t"),
            prompt("z x", "why x"),
        ]
        item = prompt("l y r", "l x r")
        changes = [prompt("a y b", "a x b"), prompt("c y d", "c x d")]
        more = [prompt("m x n", "m y n"), prompt("a x d", "a y d")]
        gate = Gate.fit([*fixed, changes[0], changes[0]])
        self.assertFalse(gate.allow(item)["exchange"])
        gate = Gate.fit(fixed + changes)
        self.assertFalse(gate.allow(item)["conflict"])
        self.assertFalse(gate.allow(item)["mutual"])
        self.assertTrue(gate.allow(item)["exchange"])
        self.assertTrue(Gate.fit([*more, *changes, *fixed]).allow(item)["mutual"])

    def test_proof(self) -> None:
        """With fixed counts, changing only the locations can change the decision."""
        gate = Gate.fit(
            [
                prompt("What is yellow ?", "yellow"),
                prompt("That yellow house.", "yellow"),
            ]
        )
        a = prompt("Two yellow flags . Two orange lights .", "Yellow flags ?")
        b = prompt("Two orange flags . Two yellow lights .", "Yellow flags ?")
        self.assertEqual(Counter(a.passage), Counter(b.passage))
        self.assertEqual(gate.allow(a), gate.allow(b))
        x = prompt("The yellow flag . The orange light .", "Who put the yellow flag ?")
        y = prompt("The orange flag . The yellow light .", "Who put the yellow flag ?")
        self.assertEqual(Counter(x.passage), Counter(y.passage))
        self.assertTrue(gate.allow(x)["conflict"])
        self.assertFalse(gate.allow(y)["conflict"])
        self.assertTrue(gate.allow(y)["missing"])
        self.assertTrue(gate.allow(y)["bag"])

    def test_preserve(self) -> None:
        """Never create an answer and never alter an accepted answer."""
        gate = Gate.fit([prompt("x b", "x"), prompt("a x", "x")])
        pq = prompt("a x r s x b t a z b", "a x b")
        answer = ("ß", ".")
        no = gate.decide(pq, ())
        out = gate.decide(pq, answer)
        self.assertEqual(set(no.values()), {()})
        self.assertEqual(set(out), set(METHODS))
        self.assertEqual(set(out.values()), {(), answer})
        self.assertEqual(out["conflict"], ())
        self.assertEqual(out["somewhere"], answer)
        self.assertEqual(out["independent"], answer)
        self.assertEqual(out["either"], answer)
        self.assertEqual(out["elsewhere"], ())
