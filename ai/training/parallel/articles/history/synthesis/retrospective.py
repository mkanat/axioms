"""Inspect one additional transfer prompted by a test error, outside the plan."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import OUT as OVERLAP
from ai.training.corpus.articles.overlap import read
from ai.training.parallel.align import anchors, intervals, replace
from ai.training.parallel.articles.history.synthesis.assess import groups
from ai.training.parallel.articles.history.synthesis.construct import readings
from ai.training.parallel.articles.history.synthesis.project import (
    WINDOW,
    after,
    match,
    vocabulary,
)
from ai.training.parallel.articles.origins import MAX_PREFIX
from ai.training.parallel.articles.propose import horizon
from ai.training.parallel.articles.words.run import alphabetic

if TYPE_CHECKING:
    from ai.training.parallel.align import Row, Span
    from ai.training.parallel.articles.history.synthesis.construct import Reading


def flank(a: Row, b: Row) -> set[Span]:
    """Collect whole changed intervals on one side of the aligned phrases."""
    return set(intervals(a, b, anchors(a, b)))


def project(p: Reading, history: dict[int, Row]) -> tuple[Row, Row]:
    """Use the observed changes in both directions without altering the new phrase."""
    j = p.winner
    a, r, s = history[j.a], history[j.r], history[j.s]
    before = r[max(0, j.z - MAX_PREFIX) : j.z]
    other = s[max(0, j.y - MAX_PREFIX) : j.y]
    u, v = j.z + j.u + 1, j.y + j.v + 1
    changes = flank(before, other) | flank(r[u : u + MAX_PREFIX], s[v : v + MAX_PREFIX])
    reverse = {(y, x) for x, y in changes}
    start = p.answers["join"][: j.v]
    rest = a[j.x + 1 + j.u :]
    return horizon(start + replace(rest, changes)), horizon(
        start + replace(rest, reverse)
    )


class Cases:
    """Track reuse of source paragraphs across different target rows."""

    def __init__(self) -> None:
        """Start a fresh accounting for each direction of change."""
        self.n = 0
        self.pages: set[str] = set()
        self.sources: set[int] = set()
        self.targets: set[int] = set()
        self.source_sets: list[set[int]] = []

    def add(self, p: Reading) -> None:
        """Include the three earlier locations and the target paragraph."""
        self.n += 1
        self.pages.add(p.page)
        self.targets.add(p.row)
        j = p.winner
        sources = {j.a, j.r, j.s}
        self.sources.update(sources)
        self.source_sets.append(sources | {p.row})

    def report(self, label: str) -> None:
        """Count groups linked by sharing at least one source or target paragraph."""
        groups: list[set[int]] = []
        for rows in self.source_sets:
            linked = set(rows)
            remaining = []
            for group in groups:
                if group.isdisjoint(rows):
                    remaining.append(group)
                else:
                    linked.update(group)
            groups = [*remaining, linked]
        print(
            label,
            self.n,
            "openings",
            len(self.targets),
            "paragraphs",
            len(self.pages),
            "articles",
            len(self.sources),
            "sources",
            len(self.sources & self.targets),
            "targets also sources",
            len(groups),
            "groups",
        )


def check(split: str) -> None:
    """Compare exact gains and losses and audit the lexical origin of each gain."""
    articles = Articles(split)
    overlap = {r for r, m in read(OVERLAP / f"{split}.tsv") if m.width >= 32 or m.whole}
    counts: Counter[str] = Counter()
    wins, losses = Cases(), Cases()
    for p in readings(split):
        if "primary" not in groups(p, overlap):
            continue
        counts["primary"] += 1
        if p.winner.r == p.winner.s:
            continue
        counts["distinct"] += 1
        page = articles.by_id(p.page)
        rows = articles.paragraphs(page)
        history = {
            n: tuple(rows[n - page.first].split())
            for n in range(max(page.first, p.row - WINDOW), p.row)
        }
        old = p.answers["join"]
        new, reverse = project(p, history)
        ref = after(tuple(rows[p.row - page.first].split()), len(p.start))
        counts["reverse"] += reverse != old
        counts["reverse-gain"] += (reverse == ref) - (old == ref)
        if new == old:
            continue
        counts["changed"] += 1
        counts["longer"] += match(new, ref) > match(old, ref)
        counts["shorter"] += match(new, ref) < match(old, ref)
        if old == ref:
            losses.add(p)
        if new == ref:
            wins.add(p)
            needed = vocabulary(new) - vocabulary(p.start)
            counts["one-source"] += any(
                needed <= vocabulary(r) for r in history.values()
            )
            phrase = " " + alphabetic(" ".join(new)) + " "
            counts["contiguous"] += any(
                phrase in " " + alphabetic(" ".join(r)) + " " for r in history.values()
            )
        if match(old, ref) != match(new, ref):
            print(split, p.page, p.row, len(p.start), match(old, ref), match(new, ref))
    print(split, counts)
    wins.report("wins")
    losses.report("losses")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", default="dev", choices=["dev", "test"])
    check(cli.parse_args().split)
