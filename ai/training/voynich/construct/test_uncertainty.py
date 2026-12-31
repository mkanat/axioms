"""Literal and cross-study checks for the spacing and substitution diagnostics."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import accumulate, permutations, product
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import END, START, windows
from .divisions import Inventory
from .gaps import expected
from .matrix import Matrix
from .mistakes import change
from .test_comparison import table
from .test_transfer import divide_all
from .uncertainty import segment, sites, substitutions
from .witnesses import support

if TYPE_CHECKING:
    from .data import Line, Rows


class Checks(unittest.TestCase):
    """Compare optimized calculations against direct enumeration."""

    def test_cuts(self) -> None:
        """Include repeated lengths and ties among endpoints."""
        for widths in ((2,), (3, 1), (2, 2, 1), (2, 1, 4, 3), (1, 1, 2, 3, 1, 4, 2)):
            for fixed in (False, True):
                choices = [
                    p
                    for p in permutations(widths)
                    if not fixed or (p[0], p[-1]) == (widths[0], widths[-1])
                ]
                counts = Counter(x for p in choices for x in accumulate(p[:-1]))
                self.assertEqual(
                    expected(widths, fixed=fixed),
                    {k: Fraction(n, len(choices)) for k, n in counts.items()},
                )

    def test_division(self) -> None:
        """A surviving division must also pass the full matrix at its new length."""
        rows: Rows = [
            ("ab", "a", "a"),
            ("a", "ba", "a"),
            ("a", "b", "a", "a"),
            ("b", "b", "a"),
            ("ab", "a"),
            ("a", "@40;", "ba"),
        ]
        matrix = Matrix(rows)
        vocab = {w for r in rows for w in r}
        for text in ("abaa", "aabbaa", "a@40;ba", "aba", "a", "x"):
            answers = {r for r in divide_all(pieces(text), vocab) if matrix.accepts(r)}
            self.assertCountEqual(answers, segment(matrix, Inventory(vocab), (text,)))

    def test_alternatives(self) -> None:
        """Include disagreements at both edges and at positions with no whole witness."""
        rows: Rows = [
            tuple(s)
            for s in ("aaba", "caa", "baab", "abb", "babc", "ccba", "abcaa", "bcbaa")
        ]
        matrix = Matrix(rows)
        local = {t for r in rows for t in windows((START, *r, END), 3)}

        def fits(row: Line, required: set[Line] | None) -> bool:
            return matrix.accepts(row) and (
                required is None
                or all(t in required for t in windows((START, *row, END), 3))
            )

        for triples in (None, local):
            for n in range(3, 6):
                for row in product("abcx", repeat=n):
                    common = sites(matrix, row, triples)
                    self.assertEqual(common is None, fits(row, triples))
                    if common is not None:
                        actual = {
                            (i, w)
                            for i in range(n)
                            for w in "abc"
                            if row[i] != w
                            and fits((*row[:i], w, *row[i + 1 :]), triples)
                        }
                        self.assertEqual(
                            set(substitutions(matrix, row, common, triples)), actual
                        )
        for i in range(32):
            p, x = change(("a", "b", "c", "a"), i, Counter(tuple("bbac")))
            self.assertIn(p, (1, 2))
            self.assertNotEqual(x, "abca"[p])

    def test_sources(self) -> None:
        """Rebuild the matrix after removing each source in turn."""
        groups: dict[str, Rows] = {
            "x": [tuple("baa")] * 4,
            "y": [tuple("aab"), tuple("aba")],
            "z": [tuple("aab"), tuple("abb")],
        }
        test: Rows = list(product("ab", repeat=3))

        def permitted(skip: str, rule: str) -> set[Line]:
            training = [r for k, rows in groups.items() if k != skip for r in rows]
            m = Matrix(training)
            triples = {t for row in training for t in windows((START, *row, END), 3)}
            return {
                r
                for r in test
                if m.accepts(r)
                and (
                    rule == "positions"
                    or all(t in triples for t in windows((START, *r, END), 3))
                )
            }

        for _, rule, _, _, accepted, independent in support(groups, test, "word"):
            hits = permitted("", str(rule))
            self.assertEqual(accepted, len(hits))
            self.assertEqual(
                independent,
                len(hits.intersection(*(permitted(k, str(rule)) for k in groups))),
            )


class Results(unittest.TestCase):
    """Confirm the original denominators and per-fold outcomes."""

    def test_membership(self) -> None:
        """Match the original counts for every representation and sample."""
        counts = {
            (r["sample"], r["panel"], r["level"], r["rule"]): r
            for r in table("witnesses")
        }
        for name, unit in (("uncertainty", "word"), ("mistakes", "unspaced")):
            for r in table(name):
                if r["group"] != "all":
                    continue
                key = r["sample"], r["panel"], unit, r.get("rule", "positions")
                self.assertEqual(counts[key]["cases"], r["lines"])
                self.assertEqual(counts[key]["accepted"], r["accepted"])
                self.assertLessEqual(
                    int(counts[key]["independent"]), int(r["accepted"])
                )
                self.assertLessEqual(
                    int(r["replacement"]), int(r["lines"]) - int(r["accepted"])
                )
        for r in table("stream"):
            if r["unit"] != "signs" and r["control"] == "text":
                unit = "word" if r["unit"] == "words" else "unspaced"
                self.assertEqual(
                    counts[("eva", r["panel"], unit, r["rule"])]["accepted"],
                    r["recorded"],
                )

    def test_peaks(self) -> None:
        """A new comparison of gap positions cannot change the predictions."""
        original = {
            (r["panel"], r["method"] + "-" + r["cutoff"]): r for r in table("sweep")
        }
        for r in table("gaps"):
            for suffix in ("", "_fixed"):
                self.assertEqual(
                    sum(int(r[x + suffix]) for x in ("above", "below", "equal")),
                    int(r["lines"]),
                )
            if (
                r["sample"] == "eva"
                and r["group"] == "all"
                and r["rule"] != "contact-0"
            ):
                baseline = original[(r["panel"], r["rule"])]
                self.assertEqual(r["matches"], baseline["gaps_correct"])
                self.assertEqual(r["proposals"], baseline["gaps_proposed"])
                self.assertEqual(r["reference"], baseline["gaps_original"])
