"""Compare every changed ending to the crossed and pooled alternatives."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.prefix.judge import decisions, present, selected, show
from ai.training.bridges.prefix.requests import WORK
from ai.training.bridges.prefix.score import records
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.prefix.judge import Passage, Votes

FORMS = ("align0", "align1", "align2", "alignall", "earlier", "reference")
SOURCES = ("pg19", "brown", "wiki")
REVIEW = Path(__file__).with_name("review.tsv")


class Change(NamedTuple):
    """A single prompt and all responses to it."""

    corpus: str
    book: str
    row: int
    pos: int
    panels: tuple[str, ...]
    items: dict[str, Passage]


def changes() -> Iterator[Change]:
    """Include any difference between any of the five writers."""
    t = Index(HERE)
    for corpus in SOURCES:
        for case in records(corpus, "test", Counter()):
            if len({case.guesses[k] for k in FORMS[:-1]}) == 1:
                continue
            q = case.query
            displays = {k: show(t, case, k) for k in FORMS}
            yield Change(corpus, q.source, q.row, q.cut, case.panels, displays)


def report(cases: list[Change], votes: Votes, label: str) -> None:
    """Compare the same prompts, counting duplicated answers once per method."""
    counts = Counter()
    books: dict[str, Counter[str]] = defaultdict(Counter)
    for c in cases:
        grades = {name: votes[p.tag()] for name, p in c.items.items()}
        for name, v in grades.items():
            different = c.items[name] != c.items["earlier"]
            ok = v == ("A", "A")
            baseline = grades["earlier"] == ("A", "A")
            counts[name] += ok
            counts[name + "_gram"] += set(v) <= set("AM")
            counts[name + "_either"] += "A" in v
            counts[name + "_different"] += different
            counts[name + "_win"] += ok and not baseline
            counts[name + "_loss"] += baseline and not ok
            books[c.book][name] += int(ok) - int(baseline)
    print(label, len(cases), len(books))
    for name in FORMS:
        sides = [bs[name] for bs in books.values()]
        delta = sum(sides)
        print(
            name,
            *(
                counts[name + x]
                for x in ("", "_gram", "_either", "_different", "_win", "_loss")
            ),
            "books",
            sum(y > 0 for y in sides),
            sum(y == 0 for y in sides),
            sum(y < 0 for y in sides),
            "omit",
            delta - max(sides, default=0),
            delta - min(sides, default=0),
        )


def read_all(rows: list[Change], votes: Votes) -> None:
    """Separate changes for one pairing from the union of all changes."""
    print("agreed", sum(a == b for a, b in votes.values()), "of", len(votes))
    for c in SOURCES:
        group = [q for q in rows if q.corpus == c]
        report(group, votes, c)
        revised = [q for q in group if q.items["align0"] != q.items["earlier"]]
        report(revised, votes, c + " learned changes")
        if c == "pg19":
            original = {(p.row, p.cut) for p in selected() if p.first == "align0"}
            for earlier in (True, False):
                matched = [
                    q for q in revised if ((q.row, q.pos) in original) == earlier
                ]
                report(matched, votes, "repeated" if earlier else "remaining")
            for k in ("once", "letters", "approved", "three"):
                report([q for q in group if k in q.panels], votes, c + " " + k)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--make", action="store_true")
    mode.add_argument("--gather", action="store_true")
    args = cli.parse_args()
    rows = list(changes())
    items = {p for q in rows for p in q.items.values()}
    if len({p.tag() for p in items}) != len(items):
        raise ValueError("Conflicting identities")
    print(Counter(q.corpus for q in rows), len(items), "distinct passages")
    if args.gather or args.make:
        present(
            items, gather=args.gather, folder=WORK / "review", saved=REVIEW, parts=32
        )
    if not args.make:
        read_all(rows, decisions(items, REVIEW))
