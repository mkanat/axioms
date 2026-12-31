"""Cross-check the adapters, projected columns and complete language counts."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter, defaultdict
from itertools import product
from typing import TYPE_CHECKING

from ai.training.example.run import observe
from ai.training.ordering.run import audit

from . import edits
from .capacity import Language
from .context import bridge
from .data import END, START, Locus, Text, windows
from .existing import verify
from .existing_order import Projection, as_letters, letters, solver
from .order import questions, rank

if TYPE_CHECKING:
    from .context import Comparisons
    from .data import Rows


class Tests(unittest.TestCase):
    """Use repeated Masses and deliberately small, exhaustive spaces."""

    def test_capacity(self) -> None:
        """Require the same count as direct use of every M cell plus local triples."""
        rows: Rows = [
            tuple(s)
            for s in (
                "a",
                "b",
                "aba",
                "bca",
                "bbb",
                "bcbbb",
                "bbab",
                "baab",
                "bbba",
                "aabb",
                "caca",
                "cab",
                "bacc",
                "cbaa",
            )
        ]
        verify(rows)
        language = Language(rows)
        full = [(START, *r, END) for r in rows]
        cells = observe(" ".join(r) for r in full)
        triples = {p for r in full for p in windows(r, 3)}
        for n in range(1, 7):
            for local in (False, True):
                hits = 0
                for r in product("abc", repeat=n):
                    ext = (START, *r, END)
                    allowed = all(
                        i - j in cells.get((x, y), set())
                        for i, x in enumerate(ext)
                        for j, y in enumerate(ext)
                    )
                    if local:
                        allowed = allowed and all(p in triples for p in windows(ext, 3))
                    self.assertEqual(allowed, language.accepts(r, local=local), r)
                    hits += int(allowed)
                self.assertEqual(hits, language.count(n, local=local))
        self.assertFalse(language.accepts(("unknown",), local=False))

    def test_encode(self) -> None:
        """An arbitrary alphabet cannot change equality or reveal an unseen item."""
        rows: Rows = [("x", "y", "x"), ("z", "z"), ("x", "a", "b", "c", "a")]
        held: Rows = [("x", "x", "z"), ("y", "x"), ("x", "x", "unknown")]
        a, b = as_letters(rows, held)
        self.assertEqual(len(b), 2)
        self.assertEqual(a[0][0][0], b[0][0][1])
        self.assertFalse(any(b[1][0][2] in w for (w,) in a))
        self.assertEqual(
            letters(a, b),
            letters([("aba",), ("cc",), ("adefd",)], [("aac",), ("aag",)]),
        )

    def test_order(self) -> None:
        """Compare subset counts and the original order masks on exactly the same bags."""
        training: Rows = [
            ("aa", "abc", "a", "bb"),
            ("xy", "c", "ab", "b"),
            ("b", "a", "a", "c", "ab"),
        ]
        p = Projection(training)
        for row in (
            tuple("baab"),
            ("c", "aa", "b", "a"),
            ("b", "c", "abc", "c", "b", "x"),
        ):
            bag = tuple(sorted(row))
            _, seen = audit(training, {bag})
            space = solver(len(row))
            winners = p.compare(space, bag, seen)
            for rule, edges, slots in questions(Text(training), p.roles, row, 0):
                if rule in {"combined", "role"}:
                    mask = winners["contrast" if rule == "role" else rule]
                    credit, _, count = space.credit(bag, row, mask)
                    stats = rank(row, edges, slots)
                    self.assertEqual(stats.metrics()[2], credit)
                    if not stats.above:
                        self.assertEqual(stats.equal, count)

    def test_edits(self) -> None:
        """No placement of the queried forms may supply the evidence for its edit."""
        rows: Rows = [("pa", "b"), ("pay", "q")]
        rows *= 20
        rows.extend(
            [
                ("ab", "q"),
                ("aby", "b"),
                ("xy", "q"),
                ("xyy", "b"),
                ("rr", "q"),
                ("rry", "b"),
            ]
        )
        forms = ("pa", "pay")
        data = edits.Evidence(rows, 1, 1)
        others = data.examples_for(("", "y"), forms)
        self.assertEqual(len(others), 3)
        self.assertTrue(all(set(x).isdisjoint(forms) for x in others))
        scores = data.rules(others, forms)
        self.assertEqual(scores["change"], Counter({"q": 3, "b": -3}))
        self.assertEqual(
            edits.changes(["tab", "tay", "ty"], 1), {("b", "y"): [("tab", "tay")]}
        )
        self.assertEqual(
            edits.changes(["tab", "yab", "yy"], -1), {("t", "y"): [("tab", "yab")]}
        )

    def test_disjoint(self) -> None:
        """Count only two nonoverlapping equal middles on the same folio."""
        training: Rows = [tuple("aaxbb"), tuple("ccxdd")]
        scores: Comparisons = defaultdict(Counter)
        held = [
            Locus("x", "1", "Q", clear=True, line=tuple("axbxcy")),
            Locus("z", "2", "Q", clear=True, line=tuple("dxe")),
        ]
        bridge(training, held, 2, scores)
        self.assertFalse(scores)
        held.append(Locus("y", "1", "Q", clear=True, line=tuple("exf")))
        bridge(training, held, 2, scores)
        self.assertEqual(scores[("distance2", "all", "window")].total(), 2)
        self.assertEqual(scores[("distance2", "line", "window")].total(), 0)
        self.assertFalse(
            edits.cases([Locus("q", "f", "Q", clear=True, line=("pa", "pay"))], 1, 1)
        )
