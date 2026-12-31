"""Resolve three deterministic development illustrations to individual source revisions."""

from __future__ import annotations

import json
import mmap
from bisect import bisect_right
from itertools import starmap, takewhile
from typing import TYPE_CHECKING, NamedTuple, TypedDict

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.confirm import CELLS, NEAREST, Cut, Evidence
from ai.training.prose.joint.check.distinct import role
from ai.training.prose.joint.check.replay import (
    LIMIT,
    WIDTH,
    Entry,
    Record,
    ballots,
    offers,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.check.replay import Offer

type Saved = tuple[
    tuple[int, int, list[tuple[int, int, int, int, int, int]], list[int]],
    int,
    int,
    int,
    int,
    list[int],
]


class Selected(TypedDict):
    """Counts and signed choices from the fixed development screen."""

    eligible: int
    preferred: int
    cut: Saved


def recover(row: Saved) -> Cut:
    """Recover the decision and ballot with no further case selection."""
    rec, page, old, actual, w, literal = row
    n, d, records, offered = rec
    detail = Evidence(n, d, tuple(starmap(Record, records)), tuple(offered))
    return Cut(detail, page, old, actual, w, (literal[0], literal[1]))


def excerpt(data: memoryview[int], at: int) -> Entry:
    """Keep X, up to eight following positions and up to seven on the left."""
    left = tuple(takewhile(bool, reversed(data[max(0, at - WIDTH + 1) : at])))
    right = tuple(takewhile(bool, data[at : at + WIDTH + 1]))
    row = tuple(map(str, (*reversed(left), *right)))
    return Entry(row, len(left), at - len(left))


class Sources(NamedTuple):
    """Perform sparse position lookups at just the three chosen X values."""

    starts: memoryview[int]
    text: memoryview[int]
    counts: memoryview[int]
    positions: memoryview[int]

    @classmethod
    def open(cls, source: Corpus) -> Sources:
        """Disable readahead on the training position maps."""
        base = source.root / "links" / "index"
        values = cls(
            *(words(base / name) for name in ("starts", "text", "counts", "positions"))
        )
        for data in values:
            if isinstance(data.obj, mmap.mmap):
                data.obj.madvise(mmap.MADV_RANDOM)
        return values

    def confirm(self, prefix: tuple[int, ...], record: Evidence) -> list[Offer]:
        """Reconstruct every legal placement and check all ten official ballots."""
        d = record.distance
        x = prefix[-d]
        a, b = self.counts[x : x + 2]
        if not 0 < b - a <= LIMIT:
            raise ValueError("Invalid origin")
        addresses = sorted(self.positions[a:b])
        if len(set(addresses)) != b - a or any(self.text[p] != x for p in addresses):
            raise ValueError("Incomplete origin positions")
        entries = (excerpt(self.text, p) for p in addresses)
        options = list(offers(tuple(map(str, prefix)), d, entries))
        if ballots(options) != record.ballots:
            raise ValueError("Different ballot for illustration")
        if any(
            self.text[r.address] != y
            for r, y in zip(record.ballots, record.offered, strict=True)
        ):
            raise ValueError("Different offered Mass")
        return options


def fragment(corpus: Paragraphs, row: int, offset: int, limit: int) -> None:
    """Print at most eight visible tokens and the word after them, with page credit."""
    page = corpus.by_row(row)
    body = corpus.text(row).casefold().split()
    before = " ".join(body[max(0, offset - limit) : offset])
    print(
        row,
        offset,
        page.title,
        page.url,
        page.revision_url,
        before,
        body[offset],
        sep="\t",
    )


def positions(items: set[int] | frozenset[int]) -> str:
    """Display the supported visible positions as signed distances."""
    return " ".join(str(-i) for i in sorted(items, reverse=True))


def illustrate(
    source: Corpus, book: Sources, cut: Cut, dev: Paragraphs, train: Paragraphs
) -> None:
    """Show the observation for the primary winner and one contributing to cells."""
    record = cut.record
    n = record.number
    prefix = source.prefix(n)
    if (
        book.text[source.one[8 * n + 5] + 1] != cut.old
        or source.opening(n)[1] != cut.actual
    ):
        raise ValueError("Different original choice or reference")
    observations = book.confirm(prefix, record)
    chosen = next(x for x in observations if x.address == record.main.address)
    other = [
        x
        for x in observations
        if x.matches and int(x.mass or 0) == record.offered[CELLS]
    ]
    united = {j for x in other for j in x.matches}
    cell = record.ballots[CELLS]
    if (len(united), len(other), other[0].address) != (
        cell.rank,
        cell.votes,
        cell.address,
    ):
        raise ValueError("Different set of positions")
    new = (
        next((x for x in other if x.matches - chosen.matches), other[0])
        if record.agrees
        else other[0]
    )
    paragraph = bisect_right(source.first, n) - 1
    print(
        "W",
        cut.w,
        "d",
        record.distance,
        "legal placements",
        len(observations),
        "K",
        record.main.rank // WIDTH + 1,
        "F",
        record.main.rank % WIDTH,
    )
    print(
        "Y matches",
        positions(chosen.matches),
        "other matches",
        positions(new.matches),
        "union",
        positions(united),
    )
    print("cells", cell, "nearest", record.ballots[NEAREST], "primary", record.main)
    print("author", end="\t")
    fragment(dev, paragraph, n - source.first[paragraph] + 1, WIDTH)
    for label, site, limit in (
        ("primary", record.main.address, WIDTH),
        ("support", new.address, WIDTH),
        ("One", source.one[8 * n + 5] + 1, 0),
        ("nearest", record.ballots[NEAREST].address, 0),
    ):
        row = bisect_right(book.starts, site) - 1
        print(label, end="\t")
        fragment(train, row, site - book.starts[row], limit)


def main() -> None:
    """Display only development illustrations with the predeclared outcome roles."""
    source = Corpus("dev")
    file = source.work / "illustrations.json"
    chosen: dict[str, Selected] = json.loads(file.read_text(encoding="utf-8"))
    book = Sources.open(source)
    with Paragraphs("dev") as dev, Paragraphs("train") as train:
        for name, selection in chosen.items():
            c = recover(selection["cut"])
            if role(c) != name:
                raise ValueError("Unexpected outcome")
            print(name, c.record.number, selection["eligible"], selection["preferred"])
            illustrate(source, book, c, dev, train)


if __name__ == "__main__":
    main()
