"""Locate repeat spellings, repeated definitions and earlier uses in the same page."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import LIMIT, OUT, read
from ai.training.initials.collect import observed, positions
from ai.training.initials.discover import WORK
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.scan import Example


def vocabulary() -> None:
    """Fold every training spelling before checking the form of a proposed word."""
    forms = set()
    for part in shards():
        with (part.directory / "words").open(encoding="utf-8") as vocab:
            for line in vocab:
                w = line.removesuffix("\n")
                if 2 <= len(w) <= 7 and w.isascii() and w.isalpha():
                    forms.add(w.upper())
    print(len(forms), "distinct folded spellings")
    (WORK / "folded").write_text(
        "".join(w + "\n" for w in sorted(forms)), encoding="utf-8"
    )


def labels() -> tuple[set[str], set[str]]:
    """Separate literal case matches from matches after folding case."""
    with (WORK / "train.short").open(encoding="utf-8") as f:
        exact = {line.split()[0] for line in f}
    with (WORK / "folded").open(encoding="utf-8") as f:
        folded = {line.rstrip("\n") for line in f}
    if not exact <= folded:
        raise ValueError("Inconsistent uppercase and folded counts")
    return exact, folded


type Pair = tuple[Words, str]


def repeated(split: str) -> set[Pair]:
    """Match only complete long form plus complete short form, with original case."""
    sought = set()
    for e in examples(split):
        answer = e.answer()
        mask = positions(e.prior, answer)
        if mask:
            sought.add((e.prior[-len(mask) :], answer))
    return {
        (r.prior[-len(r.mask) :], r.word)
        for r in observed()
        if r.mask and (r.prior[-len(r.mask) :], r.word) in sought
    }


class Location(NamedTuple):
    """Identify a single position using the split's own paragraph numbers."""

    page: str
    row: int
    col: int
    groups: tuple[str, ...]


def used(articles: Articles, first: int, e: Example, answer: str) -> bool:
    """Check for an earlier token with this spelling in any case on this page."""
    lines = articles.paragraphs(articles.by_row(e.row))
    n = e.row - first
    earlier = " ".join((*lines[:n], *lines[n].split()[: e.column]))
    return answer.casefold() in earlier.casefold().split()


def alignment(e: Example, w: str, pairs: set[Pair], exact: set[str]) -> tuple[str, ...]:
    """Describe the available positions for the target after the writer finished."""
    mask = positions(e.prior, w)
    if not mask:
        return ("unaligned",)
    kind = "gaps" if "0" in mask else "adjacent"
    if (e.prior[-len(mask) :], w) in pairs:
        return (kind, "reused")
    return (kind, "new_pair", "old_short") if w in exact else (kind, "new_pair")


def classify(split: str) -> Iterator[Location]:
    """Use the reference for analysis only. Classify every opening, even at End."""
    exact, folded = labels()
    pairs = repeated(split)
    pages = Articles(split)
    flagged = {
        row
        for row, hit in read(OUT / f"{split}.tsv")
        if hit.whole or hit.width >= LIMIT
    }
    first = set()
    visited = set()
    for e in examples(split):
        p = pages.by_row(e.row)
        groups = ["lead" if p.first == e.row else "body"]
        if p.page not in visited:
            groups.append("start")
            visited.add(p.page)
        if e.row not in flagged:
            groups.append("clear")
        w = e.answer()
        if w:
            groups.extend(("form", "len" + str(len(w))))
            groups.extend(alignment(e, w, pairs, exact))
            if w not in exact:
                groups.append("novel")
                if w not in folded:
                    groups.append("folded")
                    if w not in first:
                        groups.append("once")
                        first.add(w)
                    if e.row not in flagged and not used(pages, p.first, e, w):
                        groups.append("fresh")
        yield Location(p.page, e.row, e.column, tuple(groups))


def write(split: str) -> None:
    """Make a separate analysis file which the writers never read."""
    with (WORK / f"{split}.locations").open("w", encoding="utf-8") as f:
        for e in classify(split):
            f.write(f"{e.page}\t{e.row}\t{e.col}\t{' '.join(e.groups)}\n")


def locations(split: str) -> Iterator[Location]:
    """Read each recorded tally group in the original order."""
    with (WORK / f"{split}.locations").open(encoding="utf-8") as f:
        for line in f:
            page, r, c, groups = line.rstrip("\n").split("\t")
            yield Location(page, int(r), int(c), tuple(groups.split()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--vocabulary", action="store_true")
    args = parser.parse_args()
    if args.vocabulary:
        vocabulary()
    write(args.split)
