# ruff: file-ignore[pytest-unittest-assertion]
"""Check movements and all signs with invented, disjoint English rows."""

from __future__ import annotations

import unittest
from functools import cached_property
from io import StringIO
from itertools import pairwise, permutations, product
from typing import TYPE_CHECKING

from ai.training.inquiries.data import Example, Prompt, fold, tokenize
from ai.training.inquiries.respond.arrange import (
    Axis,
    matched,
    overlap,
    sites,
    source,
    write,
)
from ai.training.inquiries.respond.demo import BRIDGE, EASY, small
from ai.training.inquiries.respond.forms import Form, fits, observe, positions
from ai.training.inquiries.respond.live import Reader
from ai.training.inquiries.respond.place import Plan, slots
from ai.training.inquiries.respond.reply import Batch, Inputs

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words


def direct(row: Words, q: Words, a: Words) -> set[tuple[Form, int, int]]:
    """Try every statement, searching the complete statement in the passage."""
    spans = set()
    for parts in ((q[1:],), (q[1:2], q[2:])):
        blocks = (a, *parts)
        for order in permutations(range(len(blocks))):
            for gaps in product(
                ((), ("x",), ("y",), ("x", "x"), ("y", "y"), ("x", "y"), ("y", "x")),
                repeat=len(blocks) - 1,
            ):
                if len(a) + len(q) - 1 + sum(map(len, gaps)) > len(row):
                    continue
                if any(
                    (i, j) == (1, 2) and not gaps[k]
                    for k, (i, j) in enumerate(pairwise(order))
                ):
                    continue
                statement = blocks[order[0]]
                for gap, part in zip(gaps, order[1:], strict=True):
                    statement += gap + blocks[part]
                for i in range(len(row) - len(statement) + 1):
                    if row[i : i + len(statement)] == statement:
                        spans.add((Form(q[:1], order, gaps), i, i + len(statement)))
    return spans


class Induction(unittest.TestCase):
    """Check the rules governing variations and boundaries."""

    def test_overlaps(self) -> None:
        """Preserve both admissible positions when a Collection overlaps itself."""
        self.assertEqual(tuple(positions(tuple("aaa"), tuple("aa"))), (0, 1))
        self.assertEqual(tuple(positions(tuple("abc"), ())), ())

    def test_every_order(self) -> None:
        """Reconstruct all arrangements independently on every short binary paragraph."""
        count = 0
        for body in product("xy", repeat=2):
            q = ("q", *body)
            for row in product("xy", repeat=5):
                for a in (("x",), ("y",)):
                    actual = {
                        (m.form, m.start, m.stop)
                        for m in fits(row, q, a, last=".")
                        if len(m.form.head) == 1
                    }
                    expected = direct(row, q, a)
                    self.assertEqual(actual, expected)
                    count += len(actual)
        self.assertGreater(count, 200)

    def test_variation(self) -> None:
        """Multiplying one example must never substitute for distinct paragraphs."""
        self.assertFalse(observe(lambda: small()[:2] * 6).rules)
        fixed = tuple(
            Example(Prompt((*p.passage[:-2], "1910", "."), p.question), ("1910",))
            for p, _ in small()
        )
        self.assertFalse(observe(lambda: fixed).rules)
        r = observe(small)
        self.assertEqual((r.q_end, r.p_end), ("?", "."))
        self.assertEqual(len(r.rules), 1)
        form = next(iter(r.rules))
        self.assertEqual(form.view(), "when was X Y → X was Y in A")
        self.assertEqual(r.rules[form].complete, 3)

    def test_input_order(self) -> None:
        """Reversing the rows cannot change a fully witnessed decision on this panel."""
        r = Reader(observe(lambda: tuple(reversed(small()))))
        self.assertEqual(r.predict(EASY), Reader(observe(small)).predict(EASY))

    def test_boundary(self) -> None:
        """Do not cross the observed closing Mass or hide an unlicensed interval."""
        q = tuple("qxyz")
        a = ("a",)
        self.assertFalse(list(fits(tuple("a.xyz"), q, a, last=".")))
        self.assertIn(
            "q X → A t t t X",
            [f.form.view() for f in fits(tuple("atttxyz"), q, a, last=".")],
        )
        self.assertFalse(
            [
                f
                for f in fits(tuple("attttxyz"), q, a, last=".")
                if len(f.form.head) == 1
            ]
        )

    def test_non_english_marks(self) -> None:
        """Discover different terminal Masses if the observations demand them."""
        changed = tuple(
            Example(Prompt((*q.passage[:-1], "!"), (*q.question[:-1], "@")), a)
            for q, a in small()
        )
        r = Reader(observe(lambda: changed))
        self.assertEqual(
            (r.inventory.record.q_end, r.inventory.record.p_end), ("@", "!")
        )
        self.assertEqual(r.predict(EASY)["place"], ())
        q = Prompt((*EASY.passage[:-1], "!"), (*EASY.question[:-1], "@"))
        self.assertEqual(r.predict(q)["place"], ("1918",))


class Statement(unittest.TestCase):
    """Check proposal construction and whether the resulting evidence transfers."""

    @cached_property
    def r(self) -> Reader:
        """Begin every trial without the large corpora."""
        return Reader(observe(small))

    def test_anchor(self) -> None:
        """A new spelling appears in the answer without ever appearing in training."""
        self.assertEqual(self.r.predict(EASY)["place"], ("1918",))
        self.assertFalse(self.r.predict(EASY)["single"])
        self.assertFalse(self.r.predict(BRIDGE)["place"])
        q = Prompt(tokenize("X was rebuilt in 1967."), tokenize("Where was X rebuilt?"))
        self.assertFalse(any(self.r.predict(q).values()))

    def test_sides(self) -> None:
        """Require both observed words around a missing interval when available."""
        record = self.r.inventory.record
        left, right = ("l",), ("r",)
        form = Form(("q",), (1, 0, 2), ((), ()))
        plan = Plan(form, next(iter(record.rules.values())), (left, right), left, right)
        self.assertEqual(
            [(s.lo, s.hi) for s in slots(plan, tuple("lxrl.rylr"), record)], [(1, 2)]
        )
        self.assertFalse(list(slots(plan, tuple("l.r"), record)))

    def test_axes(self) -> None:
        """Keep the signs of the positions even for repeated words."""
        a = Axis(("red", "sky"), ("blue",))
        b = Axis(("blue",), ("red", "sky"))
        self.assertEqual(a.score(b), (0, 0))
        self.assertEqual(a.score(a), (3, 3))
        self.assertEqual(matched(tuple("xyyx"), tuple("xxyx")), (1, 3))
        self.assertEqual(overlap(tuple("xyy"), tuple("xxy")), 2)
        self.assertEqual(a.unordered(b), (0, 2))

    def test_earliest(self) -> None:
        """Use the supporting passage row and respect its terminal mark."""
        p = Prompt(tokenize("Blue rail. Grey rail. Red rail."), tokenize("Grey?"))
        found = tuple(sites(fold(p.passage), ("rail",), "."))
        self.assertEqual(len(found), 3)
        self.assertEqual(source(p, found), ("Grey", "rail", "."))
        self.assertEqual(
            source(p._replace(question=("none",)), found), ("Blue", "rail", ".")
        )

    def test_intact(self) -> None:
        """Let the source choose the cut in the question."""
        x, y = write(self.r.inventory, EASY, ("1918",))
        out = x.say(EASY, ".")
        self.assertEqual(out["arrange"], EASY.passage)
        self.assertNotEqual(out["head"], EASY.passage)
        self.assertNotEqual(out["reverse"], EASY.passage)
        self.assertEqual(out["one"], ())
        self.assertTrue(all(a == ("1918",) for a in x.against(y).values()))

    def test_competition(self) -> None:
        """Prefer the correct answer despite a faulty choice of the earlier split."""
        x, y = write(self.r.inventory, BRIDGE, ("1850",), ("1851",))
        self.assertEqual(x.against(y)["signed"], ("1851",))
        self.assertEqual(x.against(y)["ahead"], ("1850",))
        self.assertEqual(y.say(BRIDGE, ".")["arrange"][:2], ("The", "was"))

    def test_batch(self) -> None:
        """Record every position and permit abstention when no answer is present."""
        out = StringIO()
        run = Batch(
            self.r.inventory, iter([Inputs((), ()), Inputs(("1918",), ())]), out
        )
        self.assertFalse(any(run(EASY).values()))
        self.assertEqual(run(EASY)["arrange"], EASY.passage)
        self.assertEqual(len(out.getvalue().splitlines()), 3)
