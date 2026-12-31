"""Try distinguishing origins by the positions they cannot exchange."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.interiors.run import sample
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples, project
from ai.training.parallel.revision.contrast.reading import items
from ai.training.parallel.revision.contrast.run import (
    CORPORA,
    Answer,
    Pair,
    grade,
    prompt,
    report,
)
from ai.training.parallel.revision.later.controls import pool
from ai.training.parallel.revision.signals import locate, shared

if TYPE_CHECKING:
    from ai.training.parallel.revision.contrast.run import Scores
    from ai.training.parallel.revision.later.controls import Events

RADII = (1, 2, 4, 8)


def columns(index: Index, word: str, cap: int) -> tuple[Events, ...]:
    """Stop on the row marker in either direction and keep each distance."""
    tables: tuple[Events, ...] = tuple(Counter() for _ in range(max(RADII)))
    code = index.ids.get(word, -1)
    for i in sample(index.witnesses([code], 1), cap):
        for sign in (-1, 1):
            for d, table in enumerate(tables, 1):
                w = index.text[i + sign * d]
                table[(sign * d, w)] += 1
                if not w:
                    break
    return tables


def unique(a: Events, b: Events, c: Events) -> tuple[Fraction, Fraction]:
    """Measure how many positions unique to A among A and B were shared by C."""
    only = a.keys() - b.keys()
    joined = only.intersection(c)
    return (
        Fraction(len(joined), max(1, len(only))),
        Fraction(sum(a[x] for x in joined), max(1, sum(a[x] for x in only))),
    )


def prefer(a: Events, b: Events, c: Events) -> Scores:
    """Compare sets of observed positions and how often each side uses them."""
    u = unique(a, b, c)
    v = unique(b, a, c)
    x, y, z = a.total(), b.total(), c.total()
    m = n = o = 0
    for k in a.keys() | b.keys():
        d = a[k] * y - b[k] * x
        sign = (d > 0) - (d < 0)
        m += sign * a[k]
        n += sign * b[k]
        o += sign * c[k]
    vote = Fraction(o, max(1, z))
    middle = (Fraction(m, max(1, x)) + Fraction(n, max(1, y))) / 2
    return {
        "shared": shared(a, c) - shared(b, c),
        "set": u[0] - v[0],
        "count": u[1] - v[1],
        "vote": vote,
        "center": vote - middle if z else Fraction(),
    }


class Positions:
    """Keep the corpus and the recently requested tables."""

    def __init__(self, index: Index, cap: int) -> None:
        """Compute only items identified in a current prompt."""

        @lru_cache(maxsize=4)
        def tables(word: str) -> tuple[Events, ...]:
            return columns(index, word, cap)

        self.tables = tables

    def write(self, text: str) -> Answer:
        """Compare sources in a single prefix and project both possible reports."""
        x, y = examples(text)
        (s,) = locate(x, y)
        tables = [self.tables(w) for w in s]
        accum: list[Events] = [Counter() for _ in tables]
        margins = {}
        for i in range(max(RADII)):
            for cur, parts in zip(accum, tables, strict=True):
                cur.update(parts[i])
            if i + 1 in RADII:
                for label, observed in (
                    ("signed", accum),
                    ("pooled", [pool(r) for r in accum]),
                ):
                    for rule, d in prefer(*observed).items():
                        margins[f"{label}_{i + 1}_{rule}"] = d
        return Answer(project(x, separate=False), project(y, separate=False), margins)


def run(source: str, cap: int, *, trace: bool) -> None:
    """Evaluate every proposed measure on the exploratory comparisons."""
    positions = Positions(Index(ROOT / source / "index"), cap)
    results = []
    for t in items():
        c = grade(positions.write(prompt(t, 2)), tokenize("Mino for Zoro."))
        d = grade(positions.write(prompt(t, 3)), tokenize("Reno for Zoro."))
        if trace:
            print(
                t.name, *(f"{key}={float(c[key]):.6g},{float(d[key]):.6g}" for key in c)
            )
        results.append(Pair(t, c, d))
    report(source, results, list(results[0].c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=CORPORA, default="pg19")
    parser.add_argument("--cap", type=int, default=20000)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    run(args.corpus, args.cap, trace=args.trace)
