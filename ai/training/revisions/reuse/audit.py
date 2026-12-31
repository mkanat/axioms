"""Reconstruct the blind decisions using explicit locations and literal tuple matches."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.issue import folder, shards
from ai.training.revisions.reuse.reveal import joined

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.reuse.exchange import Passage, Words
    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.reveal import Outcome
    from ai.training.revisions.reuse.rules import Draft

type Cells = set[tuple[int, str]]


class Change(NamedTuple):
    """An earlier interval recognized in both directions."""

    x: Words
    y: Words
    i: int
    j: int


def recover(source: Passage) -> Iterator[Change]:
    """Find changes by looking up common anchor occurrences in both orders."""
    if source.old == source.new:
        return
    pairs = [list(pairwise(("\0", "\0", *s, "\1", "\1"))) for s in source]
    a, b = pairs
    ca, cb = Counter(a), Counter(b)
    old = {k: i for i, k in enumerate(a) if ca[k] == cb[k] == 1}
    new = {k: j for j, k in enumerate(b) if ca[k] == cb[k] == 1}
    adj = set(pairwise(new))
    for p, q in pairwise(old):
        if (p, q) not in adj:
            continue
        i, j = old[p], new[p]
        ei, ej = old[q] - 2, new[q] - 2
        while i < ei and j < ej and source.old[i] == source.new[j]:
            i += 1
            j += 1
        while i < ei and j < ej and source.old[ei - 1] == source.new[ej - 1]:
            ei -= 1
            ej -= 1
        margins = min(i, 2) + min(len(source.old) - ei, 2)
        if margins >= 2 and 1 <= ei - i <= 5 and 1 <= ej - j <= 5:
            yield Change(source.old[i:ei], source.new[j:ej], i, j)


def occurrences(row: Words, x: Words) -> Iterator[int]:
    """Enumerate all uses including overlapping ones."""
    for i in range(len(row) - len(x) + 1):
        if row[i : i + len(x)] == x:
            yield i


def positions(row: Words, x: Words, i: int) -> Cells:
    """Represent the occupied positions as literal signed pairs."""
    cells = set()
    cells.update((j - i, row[j] if j >= 0 else "\0") for j in range(max(i - 6, -1), i))
    end = i + len(x) - 1
    cells.update(
        (j - end, row[j] if j < len(row) else "\1")
        for j in range(end + 1, min(end + 7, len(row) + 1))
    )
    return cells


def form(x: Words, y: Words) -> bool:
    """Test letter agreement by matching prefixes and residual suffixes."""
    a, b = ("".join(c for t in z for c in t.casefold() if c.isalnum()) for z in (x, y))
    span = min(len(a), len(b))
    m = next((i for i in range(span) if a[i] != b[i]), span)
    n = next((i for i in range(1, span - m + 1) if a[-i] != b[-i]), span - m + 1) - 1
    return m + n >= 3 and 4 * (m + n) >= 3 * max(len(a), len(b))


class Check(NamedTuple):
    """A possible location and the two wordings that would resolve it."""

    x: Words
    y: Words
    old: Words
    new: Words
    score: int


def inspect(page: Written) -> tuple[list[str], list[Check]]:
    """Enumerate all prior sources and rebuild the entire Signed article."""
    head = page.article.head.passage
    earlier = list(recover(head))
    output = page.article.following.copy()
    checks: list[Check] = []
    if not earlier:
        if page.proposals:
            raise ValueError("No anchor for an issued proposal")
        return output, checks
    occupied: dict[Words, Cells] = {}
    for source in earlier:
        for block in (source.x, source.y):
            occupied[block] = set().union(
                *(positions(head.new, block, i) for i in occurrences(head.new, block))
            )
    for r, text in enumerate(output):
        row = tuple(text.split())
        available = sorted(
            {(i, x) for x in {c.x for c in earlier} for i in occurrences(row, x)},
            key=lambda t: (t[0], -len(t[1])),
        )
        d = page.proposals.get(r)
        if bool(d) != bool(available):
            raise ValueError("Different opportunities")
        if d is not None:
            output[r], more = _row(head, earlier, row, d, occupied)
            checks.extend(more)
    return output, checks


def _row(
    head: Passage,
    old: list[Change],
    row: Words,
    issued: Draft,
    occupied: dict[Words, Cells],
) -> tuple[str, list[Check]]:
    lookup: dict[int, list[Change]] = defaultdict(list)
    for c in old:
        for i in occurrences(row, c.x):
            lookup[i].append(c)
    result = []
    checks: list[Check] = []
    start = 0
    for i, options in sorted(lookup.items()):
        if i < start:
            continue
        x = max((c.x for c in options), key=len)
        y = Counter(c.y for c in options if c.x == x).most_common(1)[0][0]
        here = positions(row, x, i)
        support = max(
            len(here & positions(head.old, x, c.i) & positions(head.new, y, c.j))
            for c in options
            if c.x == x and c.y == y
        )
        difference = len(here & occupied[y]) - len(here & occupied[x])
        take = (
            not occupied[x]
            and not list(occurrences(head.old, y))
            and support >= 4
            and form(x, y)
        )
        chosen = y if take else x
        mark = issued.offers[len(checks)]
        if (i, x, y, support, difference, chosen) != (
            mark.i,
            mark.x,
            mark.y,
            mark.best.same,
            mark.contrast.same,
            issued.assignments["signed"][len(checks)],
        ):
            raise ValueError("Different position, claim, mask or vote")
        result.extend((*row[start:i], *chosen))
        start = i + len(x)
        before = ("\0", *row[:i])[-2:]
        after = (*row[start:], "\1")[:2]
        checks.append(Check(x, y, before + x + after, before + y + after, difference))
    if len(checks) != len(issued.offers):
        raise ValueError("Missing occurrence")
    return " ".join((*result, *row[start:])), checks


def exact(lines: list[str], wanted: set[Words]) -> Counter[Words]:
    """Count short ordered Collections, preserving legal boundaries and overlaps."""
    sizes: dict[str, set[int]] = defaultdict(set)
    for span in wanted:
        sizes[span[0]].add(len(span))
    c: Counter[Words] = Counter()
    for line in lines:
        row = ("\0", *line.split(), "\1")
        for i, w in enumerate(row):
            if w in sizes:
                for n in sizes[w]:
                    if i + n <= len(row) and (s := row[i : i + n]) in wanted:
                        c[s] += 1
    return c


def decision(rows: list[str], truth: Outcome, checks: list[Check]) -> int | None:
    """Find the first completed two-use test by an independent occurrence count."""
    if len(checks) < 2:
        return None
    needed = {p for c in checks for p in (c.old, c.new)}
    old = exact(rows, needed)
    new = exact(truth.body, needed)
    first: dict[tuple[Words, Words], tuple[int, int]] = {}
    for c in checks:
        if old[c.old] != 1 or old[c.new] or new[c.old] + new[c.new] != 1:
            continue
        sign = 1 if new[c.new] else -1
        t, z = first.setdefault((c.x, c.y), (sign, c.score))
        if sign != t:
            gap = sign * (c.score - z)
            return int(gap > 0) - int(gap < 0)
    return None


def values(path: Path, fields: str, wanted: dict[str, str]) -> list[int]:
    """Read one uniquely identified row from the original report."""
    with path.open(encoding="utf-8") as file:
        (row,) = (
            r
            for r in csv.DictReader(file, delimiter="\t")
            if r.items() >= wanted.items()
        )
    return [int(row[k]) for k in fields.split()]


def verify(sample: str) -> None:
    """Compare both complete-row and local decisions without reusing the writer."""
    work = folder(sample, paired=False)
    c: Counter[str] = Counter()
    for record, truth in joined(work, shards(sample), paired=False):
        proposed, checks = inspect(record)
        rows = record.article.following
        remaining = Counter(truth.body)
        originals = Counter(rows) & remaining
        revised = Counter(proposed) & remaining
        c.update(
            count=len(rows),
            copy=originals.total(),
            gain=(revised - originals).total(),
            loss=(originals - revised).total(),
            places=len(checks),
        )
        answer = decision(rows, truth, checks)
        if answer is not None:
            c[str(answer)] += 1
    reported = values(work / "totals.tsv", "old_rows copy places", {"period": "all"})
    reported.extend(
        values(work / "rows.tsv", "gains losses", {"period": "all", "rule": "signed"})
    )
    reported.extend(
        values(
            work / "choices.tsv",
            "win tie lose",
            {"group": "first", "rule": "difference"},
        )
    )
    if reported != [
        c[k] for k in ("count", "copy", "places", "gain", "loss", "1", "0", "-1")
    ]:
        raise ValueError((c, reported))
    print(sample, "verified", *reported)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("pilot", "dev", "test", "reserve"))
    verify(parser.parse_args().sample)
