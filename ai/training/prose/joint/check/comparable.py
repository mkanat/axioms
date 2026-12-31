"""Compare original and reordered proposals when either order would change One."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from itertools import groupby
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.orders import (
    ORIGINAL,
    STRICT,
    choices,
    sample,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.prose.joint.check.orders import Choice, Query

LEVELS = ("changed", "rank", "ballot")


def matching(q: Query, values: Iterable[Choice], old: int) -> dict[str, Counter[int]]:
    """Form nested sets using only the recorded ballots and the writer's words."""
    if q.primary == old:
        raise ValueError("Original choice was not a change")
    groups: dict[str, Counter[int]] = {name: Counter() for name in LEVELS}
    for c in values:
        if c.flags & ORIGINAL or not c.flags & STRICT or c.reply(q, old) == old:
            continue
        groups["changed"][c.y] += 1
        if c.ballot.rank == q.ordinary.rank:
            groups["rank"][c.y] += 1
            if c.ballot[1:] == q.ordinary[1:]:
                groups["ballot"][c.y] += 1
    return groups


class Answers(NamedTuple):
    """The two original choices, reference and page for a single comparison."""

    old: int
    ordinary: int
    actual: int
    page: int


@dataclass
class Totals:
    """Sum expected gains and losses, giving every opening one unit of weight."""

    pages: set[int] = field(default_factory=set)
    n: int = 0
    orders: int = 0
    words: int = 0
    varies: int = 0
    one: int = 0
    ordinary: int = 0
    order_results: list[float] = field(default_factory=list)
    word_results: list[float] = field(default_factory=list)
    shared: list[float] = field(default_factory=list)

    def add(self, a: Answers, alternate: Counter[int]) -> None:
        """Store expected hits and count shared hits as ties."""
        if a.old in alternate or a.ordinary == a.old:
            raise ValueError("Both orders must change One")
        self.pages.add(a.page)
        self.n += 1
        self.orders += alternate.total()
        self.words += len(alternate)
        self.varies += alternate.total() != alternate[a.ordinary]
        self.one += a.old == a.actual
        self.ordinary += a.ordinary == a.actual
        hits = alternate[a.actual] / alternate.total()
        self.order_results.append(hits)
        self.word_results.append((a.actual in alternate) / len(alternate))
        if a.ordinary == a.actual:
            self.shared.append(hits)

    def report(self, scope: str) -> None:
        """Give original hits, expected alternative hits and paired differences."""
        rivals = fsum(self.order_results)
        tied = fsum(self.shared)
        print(
            scope,
            self.n,
            len(self.pages),
            self.orders,
            self.words,
            self.varies,
            self.one,
            self.ordinary,
            *(
                f"{x:.3f}"
                for x in (
                    rivals,
                    fsum(self.word_results),
                    tied,
                    self.ordinary - tied,
                    rivals - tied,
                )
            ),
        )


def report(source: Corpus) -> None:
    """Use the same audit sample and the recorded decisions for all orderings."""
    previous = words(source.work / "original")
    pages = words(source.prose / source.split / "pages")
    groups = {
        prefix + level + kind: Totals()
        for level in LEVELS
        for kind in ("", "_different")
        for prefix in ("", "first_")
    }
    cases = groupby(choices(source), key=lambda row: row.n)
    for q, (n, row) in zip(sample(source), cases, strict=True):
        if q.n != n:
            raise ValueError("Out of order")
        levels = matching(q, row, previous[n])
        page = pages[bisect_right(source.first, n) - 1]
        a = Answers(previous[n], q.primary, source.opening(n)[1], page)
        for key, alternatives in levels.items():
            for kind in ("", "_different"):
                if kind:
                    alternatives.pop(q.primary, None)
                if alternatives:
                    total = groups[key + kind]
                    if page not in total.pages:
                        groups["first_" + key + kind].add(a, alternatives)
                    total.add(a, alternatives)
    print(
        "scope n pages orders words varies one ordinary by_order by_word shared win loss"
    )
    for key, totals in groups.items():
        totals.report(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    report(Corpus(parser.parse_args().dataset))
