"""Show the originals, four book witnesses and every later transfer for one case."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.bridges.compare import partner
from ai.training.bridges.further.longer.confirm import records
from ai.training.bridges.further.longer.forecast import trials
from ai.training.bridges.further.longer.reading import items, ratings
from ai.training.bridges.further.longer.rows import PANELS, load
from ai.training.bridges.further.trace import excerpt
from ai.training.bridges.independent import original
from ai.training.bridges.probe import Evidence
from ai.training.bridges.readings import displays
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.further.longer.rows import Case


def first(g: Case) -> None:
    """Retrieve the original rows and their Tatoeba contributors."""
    groups = read()
    n = g.frame.group
    group = groups[n]
    print(
        "A",
        n,
        group.pairs(group.winner),
        group.share,
        "paired",
        g.frame.proposed(groups),
    )
    source = original()
    for text in sorted(
        {v for r in displays() if r.group == n for v in (r.first, r.second)}
    ):
        print(*source[text])


def trace(panel: str, n: int, sign: int, *, reading: bool) -> None:
    """Follow successful, failed and excluded offers with the same identities."""
    g = load(panel)[n]
    first(g)
    table = Index(PG / "index")
    books = Books.find(table)
    for w, end in zip(g.words, g.ends, strict=True):
        print("B", w, excerpt(table, books, end))
    if reading and panel == "both":
        grades = ratings()
        for item in items():
            if item.group == n:
                print("D", item.edge, grades[item.label()], item.a, item.b)
    t = trials()[g]
    seen = records("e100")
    balanced = t.selected(sign, "equal")
    for r in t.selected(sign, "all"):
        print(
            "D",
            "equal" if r in balanced else "additional",
            g.words[r.donor],
            r.word,
            r.books,
            excerpt(table, books, r.first),
        )
        for k, name in enumerate(("row", "fixed", "cross")):
            w = g.words[partner(k, r.donor)]
            e = seen.get((w, r.word, sign), Evidence())
            print(
                "E",
                name,
                w,
                r.word,
                e.books,
                excerpt(table, books, e.first) if e.first else "",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int)
    parser.add_argument("--panel", choices=PANELS, default="both")
    parser.add_argument("--sign", type=int, choices=(-1, 1), default=1)
    parser.add_argument("--positions-only", action="store_true")
    args = parser.parse_args()
    trace(args.panel, args.group, args.sign, reading=not args.positions_only)
