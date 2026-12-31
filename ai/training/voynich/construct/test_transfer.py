"""Literal alternatives to the interval and division code."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import pairwise, permutations, product
from typing import TYPE_CHECKING

from ai.training.ordering.orders import strongest as original
from ai.training.voynich.grammar import pieces

from .data import END, START, Text, windows
from .divisions import RULES, Grammar, Inventory, strongest
from .intervals import Intervals, opportunities
from .units import shifted

if TYPE_CHECKING:
    from .data import Line, Rows


def divide_all(plain: Line, vocabulary: set[str]) -> list[Line]:
    """List every placement of spaces with no matrix pruning."""
    answers = []
    for flags in product((0, 1), repeat=len(plain) - 1):
        points = [0, *(i + 1 for i, flag in enumerate(flags) if flag), len(plain)]
        row = tuple("".join(plain[i:j]) for i, j in pairwise(points))
        if vocabulary.issuperset(row):
            answers.append(row)
    return answers


class Tests(unittest.TestCase):
    """Check the mathematical shortcuts on tiny exhaustive examples."""

    def test_divisions(self) -> None:
        """Compare winners to the original English order solver, including unequal lengths."""
        rows: Rows = [
            ("a", "b", "aa"),
            ("ba", "ba", "b"),
            ("aaa", "a"),
            ("a", "a", "b", "b"),
            ("ba", "ab"),
            ("a", "@40;"),
        ]
        text = Text(rows)
        grammar = Grammar(text)
        lexical = Inventory(set(text.words) | {"bb", "aba", "a@40;"})
        for s in ("babaabb", "bbaaba", "a@40;bb", "aaaaaa", "abb", "aa", "c"):
            plain = pieces(s)
            graph = lexical.graph(plain)
            raw = divide_all(plain, lexical.words)
            for rule in RULES:
                paths = grammar.solve(graph, rule)
                admitted = {r: g for r in raw if (g := grammar.check(r, rule))}
                self.assertEqual(sum(p.total for p in paths.values()), len(admitted))
                self.assertEqual(set(paths), set(map(len, admitted)))
                for n in (*paths.keys(), 0):
                    choices = [r for r in admitted if not n or len(r) == n]
                    state = paths[n] if n else strongest(paths)
                    self.assertEqual(
                        state.total if n else int(bool(state.total)),
                        len(choices) if n else int(bool(choices)),
                    )
                    if not choices:
                        continue
                    eligible = (1 << len(choices)) - 1
                    best = original(
                        eligible,
                        (
                            (Fraction(v), 1 << i)
                            for i, r in enumerate(choices)
                            for v in admitted[r]
                        ),
                    )
                    self.assertEqual(best.bit_count(), state.tied)
                    self.assertEqual(
                        {r for i, r in enumerate(choices) if best >> i & 1},
                        {r for r in choices if admitted[r] == state.best},
                    )
                    self.assertEqual(admitted[state.sample], state.best)

    def test_opportunities(self) -> None:
        """Include the four-place case where both ends are fixed and two can move."""
        for row in map(tuple, ("ab", "aaa", "abba", "abcb", "ababac", "abacdab")):
            for fixed in (False, True):
                orders = [
                    p
                    for p in permutations(row)
                    if not fixed or (p[0] == row[0] and p[-1] == row[-1])
                ]
                for k in (3, 4):
                    literal = Counter(t for p in orders for t in windows(p, k))
                    for x in product(set(row), repeat=k):
                        self.assertAlmostEqual(
                            opportunities(row, x, fixed=fixed), literal[x] / len(orders)
                        )

    def test_interval(self) -> None:
        """Check the frame count, repeated presentations, two donor sizes and exclusions."""
        rows: Rows = [
            tuple(r)
            for r in (
                "pabq",
                "pxq",
                "pxq",
                "zabq",
                "zxq",
                "cxj",
                "cxj",
                "cuvi",
                "puvq",
                "fuvi",
                "ab",
                "x",
                "uv",
                "cex",
            )
        ]
        evidence = Intervals(Text(rows))
        pair = ("a", "b")
        self.assertFalse((START, END) in evidence.frames)
        for width, donor, count in ((1, ("x",), 2), (2, ("u", "v"), 1)):
            links = evidence.links(width)[pair]
            self.assertEqual(links[donor], count)
            expansions = dict(evidence.extend(pair, links))
            self.assertEqual(expansions[tuple("cab")], count)
            self.assertNotIn(tuple("abq"), expansions)
            self.assertNotIn(tuple("pabq"), expansions)
            self.assertEqual(expansions[tuple("cabj" if width == 1 else "cabi")], count)

    def test_offset(self) -> None:
        """A shifted boundary that reaches End leaves no empty token."""
        self.assertEqual(shifted((b"ab", b"cd", b"e")), (b"abc", b"de"))
        self.assertEqual(shifted((b"ab",)), (b"ab",))
