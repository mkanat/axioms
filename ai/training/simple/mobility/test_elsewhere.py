# ruff: file-ignore[pytest-unittest-assertion]
"""Check each independent context against direct collections of page positions."""

from __future__ import annotations

import unittest
from collections import defaultdict
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.mobility.corroborate import (
    KINDS,
    corpus_counts,
    matches,
    measures,
    reader,
    spelling,
)
from ai.training.simple.mobility.direct import uses
from ai.training.simple.mobility.positions import Entry
from ai.training.simple.mobility.train import encode

if TYPE_CHECKING:
    from ai.training.simple.mobility.train import Paired, Row

type Neighbor = tuple[str, str]


def context(row: Row, span: Row, d: int) -> set[Neighbor]:
    """Produce the single requested neighbor pair if observed."""
    where = uses(row, span)
    if len(where) != 1:
        return set()
    i = where[0]
    j = i + len(span)
    if i < d - 1 or len(row) - j < d - 1:
        return set()
    words = ("<start>", *row, "<end>")
    return {(words[i + 1 - d], words[j + d])}


def read(rows: list[Paired], x: Row, y: Row, d: int) -> dict[str, int]:
    """Accumulate labeled sets of observation sites."""
    seen: defaultdict[str, set[Neighbor]] = defaultdict(set)
    for source, second in rows:
        shared = any(uses(r, x) for r in (source, second)) and any(
            uses(r, y) for r in (source, second)
        )
        for role, span in [("x", x), ("y", y)]:
            for register, text in [("en", source), ("simple", second)]:
                key = "removed" if shared else f"{role}_{register}"
                seen[key].update(context(text, span, d))
    a, b, c, e = seen["x_en"], seen["x_simple"], seen["y_en"], seen["y_simple"]
    dropped = seen["removed"]
    return {
        "x_en": len(a),
        "x_simple": len(b),
        "y_en": len(c),
        "y_simple": len(e),
        "forward": len(a & e),
        "back": len(b & c),
        "en": len(a & c),
        "simple": len(b & e),
        "both": len(a & b & c & e),
        "fresh": len((b & c) - dropped),
        "turned": len({(j, i) for i, j in b} & c),
        "fresh_turned": len({(j, i) for i, j in b - dropped} & (c - dropped)),
    }


class TestIndependent(unittest.TestCase):
    """Co-occurrence, disjoint populations, same-order and reversed controls."""

    def test_all_counts(self) -> None:
        """Check every count on overlapping words and phrases, including repeats."""
        rows = [
            ("the x went", "the y went"),
            ("the y went", "a y"),
            ("x", "the x went"),
            ("z", "one p x q two"),
            ("one p y q two", "q y p"),
            ("q y p", "q y p"),
            ("x x x", "x x"),
            ("x", "x"),
            ("y", "y"),
            ("x y", "x y"),
            ("y y y", "q y p"),
            ("x x", "y y"),
        ]
        pairs = [(tuple(a.split()), tuple(b.split())) for a, b in rows]
        terms = ["x", "y", "x x", "y y", "p x", "q", "the", "z"]
        folder = Path(self.enterContext(TemporaryDirectory()))
        encode(pairs, folder)
        path = folder / "results"
        requests = set(permutations(terms, 2))
        corpus_counts(reader(folder), folder, requests, path)
        data = measures(path)
        self.assertEqual(set(data), requests)
        for (a, b), columns in data.items():
            x, y = tuple(a.split()), tuple(b.split())
            masks = [(uses(m, x), uses(n, x), uses(m, y), uses(n, y)) for m, n in pairs]
            for i, label in enumerate(("x_en", "x_simple", "y_en", "y_simple")):
                self.assertEqual(columns[label], sum(bool(r[i]) for r in masks))
            self.assertEqual(
                columns["shared"], sum(any(r[:2]) and any(r[2:]) for r in masks)
            )
            self.assertEqual(
                columns["forward"], sum(bool(r[0] and r[3]) for r in masks)
            )
            self.assertEqual(columns["back"], sum(bool(r[1] and r[2]) for r in masks))
            self.assertEqual(
                columns["proper"],
                sum(tuple(map(len, r)) == (1, 0, 0, 1) for r in masks),
            )
            for label, d in (("near", 1), ("far", 2)):
                for k, value in read(pairs, x, y, d).items():
                    self.assertEqual(columns[f"{label}_{k}"], value, (a, b, k))

    def test_bands(self) -> None:
        """Every included observation must have one partner and one switched outcome."""
        lexicon = [
            Entry((a,), (b,), 1, s)
            for a, b, s in [
                ("x", "a", 3),
                ("x", "b", 3),
                ("y", "c", 3),
                ("z", "d", 4),
                ("t", "y", 7),
                ("p", "q", 7),
            ]
        ]
        keys = [spelling(e) for e in lexicon]
        counts = {k: {"x_en": 2**i, "y_simple": 10} for i, k in enumerate(keys)}
        sites = {k: {(-1, "the" if i % 2 else "is")} for i, k in enumerate(keys)}
        for kind in KINDS:
            seen = set()
            for r in matches(kind, lexicon, counts, sites):
                self.assertEqual(len({*r.a, *r.b}), 4)
                self.assertEqual(
                    len({*r.a, *r.b}), len({*r.switches()[0], *r.switches()[1]})
                )
                self.assertTrue(seen.isdisjoint((r.a, r.b)))
                if kind in {"frequency", "both"}:
                    self.assertEqual(abs(keys.index(r.a) - keys.index(r.b)), 1)
                if kind in {"position", "both"}:
                    self.assertEqual(sites[r.a], sites[r.b])
                seen.update([r.a, r.b])
            self.assertEqual(len(seen), 0 if kind == "both" else 4)
