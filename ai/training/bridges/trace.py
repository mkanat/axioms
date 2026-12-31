"""Trace all four words, the chosen partner, proposed positions and later evidence."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.compare import Experiment, partner
from ai.training.bridges.independent import original
from ai.training.bridges.readings import displays
from ai.training.bridges.rewrite import sample
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.compare import Test


def passage(t: Index, books: Books, pos: int) -> str:
    """Show the few words closest to an original witness."""
    i, j = t.starts[t.row(pos) : t.row(pos) + 2]
    b = bisect_right(books.starts, pos) - 1
    chunk = " ".join(t.words[k] for k in t.text[max(i, pos - 4) : min(j - 1, pos + 5)])
    return f"{books.ids[b]} #{pos}  {chunk}"


def examples(t: Test, target: str | None) -> None:
    """Include remaining unsuccessful proposals to illustrate what fails."""
    w = t.group.words
    print(t.number, w, t.group.pairs(t.group.winner), t.group.share)
    sources = original()
    for text in sorted(
        {s for d in displays() if d.group == t.number for s in (d.first, d.second)}
    ):
        print(*sources[text])
    index = Index(PG / "index")
    books = Books.find(index)
    selected = {s.cell.group: s for s in sample()}.get(t.number)
    for item in t.later:
        f = item.case
        if target and w[f.donor] != target:
            continue
        print(f.sign, w[f.donor], f.word, "in", f.books, "books")
        print("from", passage(index, books, f.first))
        for h, c in enumerate(item.seen):
            marker = "chosen" if h == t.group.winner else "alternative"
            word = w[partner(h, f.donor)]
            print(
                " ",
                marker,
                word,
                c.books,
                passage(index, books, c.first) if c.first else "",
            )
    if selected:
        print("for reading", " ".join(selected.words))
    print("pairings", t.predictions)
    print("totals", t.scores())


def select(trials: list[Test]) -> None:
    """Find the most informative comparisons in either direction."""
    result: dict[int, list[int]] = defaultdict(list)
    for t in trials:
        n = t.scores()
        result[3 * n[t.group.winner] - sum(n)].append(t.number)
    for margin, which in sorted(result.items()):
        print(margin / 2, len(which), which[:5])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--group", type=int)
    parser.add_argument("--before", action="store_true")
    args = parser.parse_args()
    trials = Experiment.open().trials("main", -1 if args.before else 1)
    if args.list:
        select(trials)
    elif args.group is not None:
        examples(trials[int(args.group)], None)
    elif args.word is not None:
        for t in trials:
            if args.word in t.group.words:
                examples(t, args.word)
                break
        else:
            parser.error("No such word in the 410 main groups")
    else:
        parser.error("Supply a word, --group or --list")
