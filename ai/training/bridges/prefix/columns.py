"""Choose the first follower of a new ordered pair, using only visible origins."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from typing import NamedTuple

from ai.training.bridges.compare import partner
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.prefix.requests import source, tasks
from ai.training.bridges.sets import read
from ai.training.completion.index import Index

type Column = Counter[int]


def largest(cells: Column) -> int:
    """Resolve count ties by first appearance of a spelling in B."""
    return max(cells, key=lambda w: (cells[w], -w))


class Direct(NamedTuple):
    """Single origin and two observed origins, kept in different rows."""

    last: int
    second: int
    both: int


def direct(x: Column, u: Column) -> Direct:
    """Use the product of column counts, including every combination of witnesses."""
    last = largest(x)
    second = largest(u) if u else last
    available = x.keys() & u.keys()
    both = max(available, key=lambda w: (x[w] * u[w], x[w], -w), default=last)
    return Direct(last, second, both)


def change(x: Column, u: Column, observed: Column, fallback: int) -> dict[str, int]:
    """Balance exact alignments and independent signed columns."""
    support = {w for w in observed if w in x}
    borrowed = max(observed, key=lambda w: (observed[w], x[w], -w), default=fallback)
    joint = max(support, key=lambda w: (observed[w] * x[w], x[w], -w), default=fallback)
    common = max(support, key=lambda w: (x[w], observed[w], -w), default=fallback)
    lifted = max(
        support | {fallback}, key=lambda w: (x[w] * u[w] * (1 + observed[w]), x[w], -w)
    )
    return {"borrow": borrowed, "joint": joint, "common": common, "lift": lifted}


class Columns:
    """Access whole observed columns including their paragraph ends."""

    def __init__(self, index: Index) -> None:
        """Read the B-only index once."""
        self.table = index
        self.next = lru_cache(maxsize=2048)(self._following)
        self.second = lru_cache(maxsize=24000)(self._second)
        self.full = lru_cache(maxsize=65536)(self._aligned)
        self.base = lru_cache(maxsize=65536)(self._base)
        self.group = read()

    def _following(self, x: int) -> Column:
        text = self.table.text
        return Counter(text[p + 1] for p in self.table.witnesses([x], 1))

    def _second(self, u: int) -> Column:
        text = self.table.text
        return Counter(text[p + 2] for p in self.table.witnesses([u], 1) if text[p + 1])

    def _aligned(self, u: int, x: int) -> Column:
        text = self.table.text
        return Counter(text[p + 1] for p in self.table.witnesses([u, x], 2))

    def _base(self, u: int, x: int) -> Direct:
        return direct(self.next(x), self.second(u))

    def options(
        self, idx: int, i: int, previous: str
    ) -> tuple[dict[str, int], list[dict[str, int]]]:
        """Treat each member of the group in turn as an alternative origin."""
        g = self.group[idx]
        t = self.table
        u = t.ids.get(previous, -1)
        x = t.ids[g.words[i]]
        if self.full(u, x):
            raise ValueError("Visible pair occurred in B")
        last, second, both = self.base(u, x)
        original = {"last": last, "second": second, "both": both}
        variants = [self.full(u, t.ids[g.words[partner(k, i)]]) for k in range(3)]
        answers = [change(self.next(x), self.second(u), v, both) for v in variants]
        combined: Column = Counter()
        for v in variants:
            combined.update(v)
        original.update(
            {
                "pool_" + name: w
                for name, w in change(
                    self.next(x), self.second(u), combined, both
                ).items()
            }
        )
        return original, answers


def counts(
    base: dict[str, int], values: list[dict[str, int]], chosen: int, answer: int
) -> dict[str, int]:
    """Accumulate in half-correct units for the two alternative assignments."""
    results = {name: 2 * int(x == answer) for name, x in base.items()}
    for rule, z in values[chosen].items():
        results[rule] = 2 * int(z == answer)
        results["other_" + rule] = sum(
            int(d[rule] == answer) for j, d in enumerate(values) if j != chosen
        )
        results["wins_" + rule] = 2 * int(z == answer and base["both"] != answer)
        results["losses_" + rule] = 2 * int(z != answer and base["both"] == answer)
    return results


def report(corpus: str, split: str) -> None:
    """Compare two signed columns and borrowing directly from the changed origin."""
    table = Index(HERE)
    col = Columns(table)
    population: Counter[str] = Counter()
    metrics = {
        k: Counter()
        for k in ("all", "any", "learned", "all_three", "alpha", "new_target")
    }
    totals: Counter[str] = Counter()
    for q in tasks(source(corpus), split, population):
        base, variants = col.options(q.group, q.last, q.earlier)
        g = col.group[q.group]
        answer = table.ids.get(q.actual[0], -1) if q.actual else 0
        result = counts(base, variants, g.winner, answer)
        for part, flag in (
            ("all", True),
            ("any", max(q.support) > 0),
            ("learned", q.support[partner(g.winner, q.last)] > 0),
            ("all_three", sum(n > 0 for n in q.support) == 3),
            ("alpha", bool(q.actual and q.actual[0].isalpha())),
            ("new_target", answer not in col.next(table.ids[g.words[q.last]])),
        ):
            if flag:
                totals[part] += 1
                metrics[part].update(result)
    print(dict(population))
    for k, stats in metrics.items():
        print(k, totals[k], {name: r / 2 for name, r in stats.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default="pg19")
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    opts = parser.parse_args()
    report(opts.corpus, opts.split)
