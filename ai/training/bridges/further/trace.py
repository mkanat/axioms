"""Print one full chain, beginning with its attributed English Masses."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.bridges.compare import partner
from ai.training.bridges.further.assess import items, ratings
from ai.training.bridges.further.confirm import records
from ai.training.bridges.further.discover import WORK, load
from ai.training.bridges.further.report import trials
from ai.training.bridges.independent import original
from ai.training.bridges.probe import Evidence
from ai.training.bridges.readings import displays
from ai.training.bridges.sets import ORDERS, read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.further.discover import Group


def excerpt(t: Index, books: Books, pos: int) -> str:
    """Show a witnessed placement with its book and absolute token position."""
    book = books.ids[bisect_right(books.starts, pos) - 1]
    row = t.row(pos)
    start, end = t.starts[row : row + 2]
    text = " ".join(
        t.words[i] for i in t.text[max(start, pos - 4) : min(end - 1, pos + 5)]
    )
    return f"{book} #{pos} {text}"


def first(new: Group) -> None:
    """Recover the eight utterances and their contributors in A."""
    old = read()
    a, b = new.row.first, new.row.second
    witnesses = original()
    forms = list(displays())
    for n in (a, b):
        root = old[n]
        print("A", n, root.pairs(root.winner), root.share)
        rows = {s for d in forms if d.group == n for s in (d.first, d.second)}
        for text in sorted(rows):
            print(*witnesses[text])


def aligned(new: Group, t: Index, books: Books) -> None:
    """List the eight separate positions in B."""
    old = read()
    a, b = new.row.first, new.row.second
    print("B", new.words)
    with (WORK / "origins.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            w, n, d, i, _, k, p = line.split()
            if w not in new.words or (int(n), int(d)) not in {
                (a, new.row.sign),
                (b, new.row.direction),
            }:
                continue
            print(
                old[int(n)].words[int(i)], d, w, k, "books", excerpt(t, books, int(p))
            )


def trace(number: int, sign: int) -> None:
    """Include failures, alternative outcomes and the effect of the equal quota."""
    new = load("agree")[number]
    assignment = read()[new.row.first].winner
    t = Index(PG / "index")
    books = Books.find(t)
    first(new)
    aligned(new, t, books)
    for i, j in ORDERS[assignment]:
        print("proposed", new.words[i], new.words[j])
    shown = items()
    grades = ratings(shown)
    for r in shown:
        if r.group == number:
            print("D", r.edge, grades[r.label()], r.a, r.b)
    test = trials(100)[new]
    evidence = records("e100")
    balanced = test.selected(sign, "equal")
    for trial in test.selected(sign, "all"):
        policy = "equal" if trial in balanced else "additional"
        print(
            "D",
            policy,
            trial.rank,
            trial.books,
            "books",
            excerpt(t, books, trial.first),
        )
        for k in range(3):
            target = new.words[partner(k, trial.donor)]
            q = evidence.get((target, trial.word, sign), Evidence())
            print(
                "E",
                "chosen" if k == assignment else "alternative",
                target,
                trial.word,
                q.books,
                "books",
                excerpt(t, books, q.first) if q.first else "",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int)
    parser.add_argument("--sign", choices=(1, -1), type=int, default=1)
    args = parser.parse_args()
    trace(args.group, args.sign)
