"""Check confirmation after requiring variation outside each offered adjacency."""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.bridges.further.joint.align import MAINS, load
from ai.training.bridges.further.joint.checks import summary
from ai.training.bridges.further.joint.confirm import records
from ai.training.bridges.further.joint.continuation import release
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.further.joint.results import forward, matched, reverse
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.tables import PG, SIGNS, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.probe import Evidence, Records
    from ai.training.bridges.sets import Link

type Key = tuple[str, str, int]


def questions(rows: Iterable[Trial]) -> set[Key]:
    """Revisit only possible recipients of the forward and matched reverse offers."""
    hits = set()
    for t in rows:
        x, y, z = t.case.words
        hits.update(
            (w, r.word, r.sign) for r in t.offers if r.donor == 0 for w in (y, z)
        )
        hits.update(
            (x, r.word, s) for s in SIGNS for pair in matched(t, s) for r in pair
        )
    return hits


def varied(rows: dict[int, set[Link]]) -> bool:
    """Require both outside positions to differ across two distinct books."""
    return any(
        left != p and right != q
        for a, b in combinations(rows.values(), 2)
        for left, right in a
        for p, q in b
    )


def inspect(
    t: Index, starts: list[int], key: Key, entry: Evidence
) -> tuple[bool, bool]:
    """Confirm absence in B and D and recover the actual outside positions."""
    w, u, sign = key
    ends = t.witnesses(t.encode((w, u) if sign == 1 else (u, w)), 2)
    rows: dict[int, set[Link]] = defaultdict(set)
    for p in ends:
        book = bisect_right(starts, p) - 1
        rows[book].add((t.text[p - 2], t.text[p + 1]))
    if -1 in rows or len(rows) != entry.books or len(ends) != entry.count:
        raise ValueError("The earlier book positions disagree")
    middle = (len(starts) - 1) // 2
    return varied(rows), min(rows) < middle <= max(rows)


def recount(data: Records, asked: set[Key]) -> tuple[Records, Records]:
    """Separate confirmation in both halves from changed flanks."""
    t = Index(PG / "index")
    books = Books.find(t)
    starts = books.starts[stops(t, books)[100] :]
    flanks = {}
    halves = {}
    for i, k in enumerate(sorted(k for k in asked if k in data and data[k].books >= 2)):
        if i % 128 == 0:
            release(t)
        first, second = inspect(t, starts, k, data[k])
        if first:
            flanks[k] = data[k]
        if second:
            halves[k] = data[k]
    return flanks, halves


if __name__ == "__main__":
    tests = trials()
    observed = records()
    outside, both = recount(observed, questions(tests.values()))
    for name in MAINS:
        groups = [tests[g] for g in load(name)]
        for d in reversed(SIGNS):
            for definition, evidence in (
                ("original", observed),
                ("flanks", outside),
                ("halves", both),
            ):
                print(
                    name,
                    d,
                    definition,
                    summary([forward(t, evidence, d) for t in groups]),
                    summary([reverse(t, evidence, d) for t in groups]),
                )
