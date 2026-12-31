"""Read query counts, verify source positions and independently recount definitions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.discover import WORK
from ai.training.initials.provenance.tally import EMPTY, OUT, Hit, folded, queries
from ai.training.initials.scan import END, MARK, examples

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.initials.collect import Words
    from ai.training.initials.scan import Example


class Counts(NamedTuple):
    """Keep the case-sensitive and folded searches separate."""

    exact: Hit
    folded: Hit


type Results = dict[Words, Counts]


def hit(line: str) -> Hit:
    """Check each frequency and its optional location."""
    n, r, c = map(int, line.split())
    found = Hit(n, r, c)
    if n < 0 or (not n and found != EMPTY):
        raise ValueError("Invalid frequency record")
    return found


def read(base: Path, terms: list[Words]) -> Results:
    """Require the same queries, boundaries and order in each search."""
    result = {}
    with (
        base.with_suffix(".keys").open(encoding="utf-8") as keys,
        base.with_suffix(".exact").open(encoding="utf-8") as raw,
        base.with_suffix(".folded").open(encoding="utf-8") as lower,
    ):
        for q, line, a, b in zip(terms, keys, raw, lower, strict=True):
            col, *words = line.split()
            if tuple(words) != q or not 0 <= int(col) < len(q):
                raise ValueError("Changing query sequence")
            count = Counts(hit(a), hit(b))
            if count.exact.n > count.folded.n:
                raise ValueError("Folding removed an existing occurrence")
            for measure in count:
                if measure.n and len(q) > 1 and min(measure.row, measure.col) < 0:
                    raise ValueError("Missing multiword source")
            result[q] = count
    return result


def load(split: str) -> Results:
    """Rebuild every query from the original targets and match all count records."""
    return read(OUT / split, queries(split))


def verify_sources(table: Results, source: Articles) -> None:
    """Look up the first occurrence of every found sequence in the raw articles."""
    rows = sorted(
        (record.row, record.col, q, k)
        for q, counts in table.items()
        for k, record in enumerate(counts)
        if record.n and record.row >= 0
    )
    first = 0
    current: list[str] = []
    for row, col, q, k in rows:
        if row >= first + len(current):
            page = source.by_row(row)
            current = source.paragraphs(page)
            first = page.first
        witnessed = tuple(current[row - first].split()[col : col + len(q)])
        same = witnessed == q if k == 0 else folded(witnessed) == folded(q)
        if not same:
            raise ValueError(f"Incorrect location {row}, {col}")
    print("Verified", len(rows), "locations from", len(table), "queries", flush=True)


def matches(
    e: Example, widths: set[int], lower: set[Words]
) -> Iterator[tuple[Words, Words]]:
    """Compare candidate suffixes only at the same paragraph opening mark."""
    for length in widths:
        if len(e.prior) < length:
            continue
        start = (*e.prior[-length:], MARK)
        name = folded(start)
        if name not in lower:
            continue
        yield start, name
        if len(e.later) > 1 and e.later[1] == END:
            full = (*start, e.later[0], END)
            label = folded(full)
            if label in lower:
                yield full, label


def recount(table: Results, rows: Iterable[Example]) -> int:
    """Independently count every matching opening with or without its short form."""
    sought = {k for k in table if k[-1] in {MARK, END}}
    lower = {folded(k) for k in sought}
    sizes: dict[str, set[int]] = defaultdict(set)
    for key in lower:
        if key[-1] == MARK:
            sizes[key[-2]].add(len(key) - 1)
    exact: Counter[Words] = Counter()
    folded_count: Counter[Words] = Counter()
    n = 0
    for e in rows:
        n += 1
        if not e.prior:
            continue
        widths = sizes.get(e.prior[-1].casefold())
        if widths:
            for original, lower_case in matches(e, widths, lower):
                folded_count[lower_case] += 1
                if original in sought:
                    exact[original] += 1
    for key in sought:
        counts = table[key]
        if counts.exact.n != exact[key] or counts.folded.n != folded_count[folded(key)]:
            raise ValueError(f"Count mismatch for {key!r}")
    print(
        "Verified",
        len(sought),
        "distinct original prefixes and pairs across",
        n,
        "openings",
    )
    return n


def check(split: str) -> None:
    """Confirm the observed positions and projected counts before interpretation."""
    table = load(split)
    with (WORK / "train.short").open(encoding="utf-8") as f:
        background = {w: int(n) for line in f for w, n in [line.split()]}
    for key, counts in table.items():
        if len(key) == 1 and counts.exact.n != background.get(key[0], 0):
            raise ValueError("Mismatch with original uppercase inventory")
    verify_sources(table, Articles("train"))
    recount(table, examples("train"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=("dev", "test"), default="dev")
    check(cli.parse_args().split)
