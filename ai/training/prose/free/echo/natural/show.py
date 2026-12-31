"""Identify an author question and its first positive training witnesses."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.free.echo.natural.gather import Author
from ai.training.prose.free.echo.natural.run import target
from ai.training.prose.free.echo.natural.summary import observed
from ai.training.prose.run import home

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.echo.natural.cases import Evidence


def question(folder: Path, row: int, start: int, d: int) -> tuple[Author, Evidence]:
    """Find one eligible question by paragraph, second start and distance."""
    with (folder / "authors.tsv").open(encoding="ascii") as stream:
        for line, (_, e) in zip(stream, observed(folder), strict=False):
            a = Author.parse(line)
            if (a.row, a.start, a.d) == (row, start, d):
                return a, e
    raise ValueError("No matching question")


def display(corpus: Paragraphs, label: str, row: int, first: int, d: int) -> None:
    """Show original capitalization with the two starts counted from zero."""
    page = corpus.by_row(row)
    text = corpus.text(row).split()
    print(label, page.title, page.revision_url, "row", row)
    print(" ", first, " ".join(text[first : first + 6]))
    if d > 6:
        print("  between", " ".join(text[first + 6 : first + d]))
    if d:
        print(" ", first + d, " ".join(text[first + d : first + d + 6]))


def show(split: str, row: int, start: int, d: int, *, pilot: bool) -> None:
    """Trace real cases only after a complete run of the corresponding split."""
    a, e = question(target(split, pilot=pilot), row, start, d)
    with Paragraphs(split) as author:
        display(author, "Author", row, start - d, d)
    print("positions matched", a.matched, "available", a.available, e.flags(d))
    print("training occurrences", e.count, "varied intervals", bool(e.varied))
    path = home(pilot=pilot) / "links" / "index" / "starts"
    starts = memoryview(mapped(path)).cast("I")
    with Paragraphs("train") as train:
        for label, p in (("G", e.first), ("Same d", e.exact), ("Intact", e.intact)):
            if p:
                r = bisect_right(starts, p) - 1
                display(train, label, r, p - starts[r], 0 if label == "G" else d)
    print(
        "Wikipedia contributors, tokenized, https://creativecommons.org/licenses/by-sa/4.0/"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("row", type=int)
    parser.add_argument("start", type=int)
    parser.add_argument("d", type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    show(args.split, args.row, args.start, args.d, pilot=args.pilot)
