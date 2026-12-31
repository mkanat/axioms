"""Compare actual placement with each group's best fixed and reassigned starts."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.ledger import DATA, Matrix, Text, decisions, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from typing import TextIO


class Row(NamedTuple):
    """An event and the starts where X would actually fit."""

    page: int
    offset: int
    hits: tuple[bool, ...]


class Totals(NamedTuple):
    """The expected reassigned count is exact until display."""

    n: int
    available: int
    placed: int
    expected: Fraction
    start: int
    best: int
    won: int
    lost: int


def tally(rows: Sequence[Row]) -> Totals:
    """Preserve each proposed offset frequency under uniform reassignment."""
    proposals = Counter(r.offset for r in rows)
    fits = [sum(col) for col in zip(*(r.hits for r in rows), strict=True)]
    start = fits.index(max(fits))
    expected = Fraction(sum(n * proposals[k] for k, n in enumerate(fits)), len(rows))
    available = sum(any(r.hits) for r in rows)
    placed = sum(r.hits[r.offset] for r in rows)
    won = sum(r.hits[r.offset] and not r.hits[start] for r in rows)
    lost = sum(r.hits[start] and not r.hits[r.offset] for r in rows)
    return Totals(len(rows), available, placed, expected, start, fits[start], won, lost)


def panels(split: str) -> Iterator[tuple[str, int, bool, Row]]:
    """Select first offers before requiring six ordinary positions after a cut."""
    matrix = Matrix(DATA)
    text = Text(ROOT / "prose" / split)
    pages = numbers(ROOT / "prose" / split / "pages")
    previous = -1
    events: set[tuple[int, int, int]] = set()
    for d in decisions(DATA / f"{split}.votes"):
        h = matrix.site(d.move.index).step
        if h + d.width > 6:
            continue
        page = pages[d.row]
        first = d.row == 0 or pages[d.row - 1] != page
        key = (d.row, d.cut + h, d.width)
        names = ["all"]
        if previous != page:
            names.append("first_page")
            previous = page
        if key not in events:
            names.append("first_event")
            events.add(key)
        words = text.row(d.row)
        if len(words) < d.cut + 6:
            continue
        hits = tuple(
            words[d.cut + k : d.cut + k + d.width] == words[: d.width]
            for k in range(7 - d.width)
        )
        for name in names:
            yield name, d.width, first, Row(page, h, hits)


def totals(buckets: Sequence[Totals]) -> Totals:
    """Add comparable counts after optimizing each group separately."""
    return Totals(
        sum(b.n for b in buckets),
        sum(b.available for b in buckets),
        sum(b.placed for b in buckets),
        sum((b.expected for b in buckets), Fraction()),
        -1,
        sum(b.best for b in buckets),
        sum(b.won for b in buckets),
        sum(b.lost for b in buckets),
    )


def report(out: TextIO, name: str, items: Totals) -> None:
    """Round only for publication and preserve the paired counts."""
    n, available, placed, expected, start, best, won, lost = items
    if placed - best != won - lost:
        raise ValueError("Inconsistent paired counts")
    print(
        name,
        n,
        available,
        placed,
        f"{float(expected):.3f}",
        start,
        best,
        won,
        lost,
        file=out,
    )


def summarize(split: str) -> None:
    """Recheck the common event panels before reporting new offset controls."""
    groups: dict[str, dict[tuple[int, bool], list[Row]]] = {}
    for name, width, first, row in panels(split):
        groups.setdefault(name, {}).setdefault((width, first), []).append(row)
    with (DATA / f"{split}.placement").open(encoding="ascii") as f:
        controls = {
            r["panel"]: tuple(int(r[k]) for k in ("n", "any", "placed"))
            for r in csv.DictReader(f, delimiter=" ")
        }
    with (DATA / f"{split}.offsets").open("w", encoding="ascii") as out:
        print("panel n any placed reassigned start fixed wins losses", file=out)
        for name, items in sorted(groups.items()):
            counts = {k: tally(v) for k, v in items.items()}
            combined = totals(list(counts.values()))
            if controls[name] != combined[:3]:
                raise ValueError(("Placement mismatch", name))
            report(out, name, combined)
            for width, first in sorted(counts):
                suffix = "first" if first else "later"
                report(out, f"{name}_{width}_{suffix}", counts[(width, first)])
            for mode in ("one", "wider"):
                report(
                    out,
                    f"{name}_{mode}",
                    totals(
                        [
                            c
                            for (w, _), c in counts.items()
                            if (w == 1) == (mode == "one")
                        ]
                    ),
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    summarize(parser.parse_args().split)
