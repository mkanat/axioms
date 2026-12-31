"""Audit continuation witnesses and equality of the English and Voynich tests."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import csv
import unittest
from collections import Counter
from itertools import product

from ai.training.continuation.matrix import Matrix

from .data import MAIN
from .score import RESULTS
from .size import CORPORA, SEEDS, STEPS
from .stream import controls
from .tails import limits


def table(name: str, *, english: bool = False) -> list[dict[str, str]]:
    """Read committed counts without requiring the original text."""
    directory = RESULTS.parent / "english" / "results" if english else RESULTS
    with (directory / f"{name}.tsv").open() as src:
        return list(csv.DictReader(src, delimiter="\t"))


class Witnesses(unittest.TestCase):
    """Compare the pair walk to the literal set of allowed suffixes."""

    def test_pair(self) -> None:
        """The last word can start a new suffix by combining different witnesses."""
        training = [tuple(row) for row in ("abab", "abba", "bbaa", "aab", "aba", "bb")]
        matrix = Matrix(training)
        for length in range(1, 5):
            for chain in product("abc", repeat=length + 1):
                c = limits(matrix, chain[0], chain[1:])
                # For length one require a pair. At every further step the
                # previous two words, the candidate and the distance must agree.
                possible = all(
                    any(
                        len(r) >= len(chain) - i
                        and r[-(len(chain) - i) :][:3] == chain[i : i + 3]
                        for r in training
                    )
                    for i in range(max(1, length - 1))
                )
                self.assertEqual(c["pair"], int(possible), chain)
                self.assertLessEqual(c["frame_copy"], c["pair"])
                self.assertLessEqual(c["pair"], c["shared"])
        # The three triples start five, four and three slots from End.
        separate = Matrix([tuple(r) for r in ("abcxx", "xbcdy", "yycde")])
        self.assertTrue(limits(separate, "a", tuple("bcde"))["novel_pair"])

    def test_controls(self) -> None:
        """Neither kind of reversal can split an extended EVA unit."""
        self.assertEqual(
            controls(("a@42;bc", "de", "x", "ab"), "."),
            {
                "text": ("a", "@42;", *"bc.de.x.ab"),
                "reverse": (*"ab.x.de.a", "@42;", "b", "c"),
                "interior": ("a", "@42;", *"bc.x.de.ab"),
                "spelling": ("a", "b", "@42;", *"c.de.x.ab"),
            },
        )


class Comparisons(unittest.TestCase):
    """Check denominators and repeated measurements against the saved results."""

    def test_growth(self) -> None:
        """At full size the independent matrix and curve counts must agree."""
        words = {
            ("eva" if r["sample"] == "-1" else "brown" + r["sample"], r["panel"]): r
            for r in table("inventory", english=True)
            if r["layout"] != "sentences"
        }
        orders = {
            (r["corpus"], r["panel"], int(r["seed"]), int(r["eighths"])): r
            for r in table("growth")
        }
        self.assertEqual(set(orders), set(product(CORPORA, MAIN, SEEDS, STEPS)))
        for (name, p, seed, k), r in orders.items():
            self.assertEqual(
                r["train_words"], orders[("eva", p, seed, k)]["train_words"]
            )
            self.assertEqual(r["novel"], words[(name, p)]["unseen_types"])
            self.assertEqual(r["tokens"], words[(name, p)]["words"])
            if k == 8:
                self.assertEqual(r["accepted_spellings"], words[(name, p)]["admitted"])
                self.assertEqual(int(r["train_words"]) + int(r["tokens"]), 35069)

    def test_divisions(self) -> None:
        """Two different solvers must give the same unique answers on the original lexicon."""
        hits = {
            (r["sample"], r["panel"]): r["exact"]
            for r in table("matched-division")
            if r["inventory"] == "known"
        }
        hits.update(
            {
                ("eva", r["panel"]): r["left"]
                for r in table("benefit")
                if r["panel"] in MAIN
                and r["inventory"] == "known"
                and r["baseline"] == "-"
                and r["group"] == "all"
            }
        )
        self.assertEqual(set(hits), set(product(CORPORA, MAIN)))
        for r in table("ambiguity"):
            self.assertEqual(
                sum(int(r[k]) for k in ("one", "few", "many", "million")),
                int(r["allowed"]),
            )
            if r["minimum"] == "1" and r["corpus"] in CORPORA:
                self.assertEqual(hits[(r["corpus"], r["panel"])], r["unique"])

    def test_lengths(self) -> None:
        """Removing a short word can never recover a line that requires it."""
        allowed = {
            (r["corpus"], r["panel"], r["minimum"]): r["unique"]
            for r in table("ambiguity")
            if r["corpus"] in CORPORA and r["minimum"] == r["inventory_min"]
        }
        summary = table("minimum")
        reference = {
            (r["sample"], r["panel"], r["inventory"]): int(r["exact"])
            for r in summary
            if r["minimum"] == "1"
        }
        for r in summary:
            sample, panel = r["sample"], r["panel"]
            base = reference[(sample, panel, r["inventory"])]
            self.assertEqual(base + int(r["gain"]) - int(r["loss"]), int(r["exact"]))
            if r["inventory"] == "known" and panel in MAIN:
                self.assertEqual(allowed[(sample, panel, r["minimum"])], r["exact"])

    def test_tails(self) -> None:
        """Never credit the engine with an impossible ending."""
        possible: Counter[tuple[str, str, str]] = Counter()
        for r in table("tails"):
            key = r["sample"], r["panel"], r["size"]
            self.assertGreaterEqual(int(r["pair"]), int(r["frame_copy"]))
            if r["group"] == "multiple":
                possible[key] = int(r["pair"])
        for r in table("scale-continuation") + table("existing-continuation"):
            if (
                r["level"] == "word"
                and r["question"] == "tail"
                and r["method"] == "pair"
            ):
                key = r.get("sample", "eva"), r["panel"], r.get("size", "matched")
                self.assertIn(key, possible)
                self.assertLessEqual(int(r["multiple"]), possible[key])

    def test_reference(self) -> None:
        """The English script must reproduce the original same-line measurements."""
        for name in ("funnel", "stream", "stream-tail"):
            rows = [r for r in table(name) if r["panel"] in MAIN]
            reference = [
                {k: v for k, v in r.items() if k not in {"sample", "layout"}}
                for r in table(name, english=True)
                if r["layout"] == "eva"
            ]
            self.assertEqual(rows, reference)
