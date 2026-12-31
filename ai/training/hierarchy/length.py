"""Check whether paragraph sizes account for the benefit of scoring lost links."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import pairwise
from math import lcm
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.hierarchy.run import articles, observe, scramble_words

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.hierarchy.run import Article

# Five training counts from the WikiText experiment. Recheck with --verify.
COUNTS = (25_359_737, 23_795_535, 22_754_126, 22_229_193, 21_712_368)
type Table = list[list[int]]


def tables(name: str, rows: Article) -> Iterator[tuple[str, Table]]:
    """Vary the number assigned to each pair, preserving every gap and distance."""
    sets = list(map(set, rows))
    yield "shared", [[len(a & b) for b in sets] for a in sets]
    # Scale by one common denominator per document to preserve exact ties.
    scale = lcm(*{len(a) + len(b) for a in sets for b in sets})
    yield (
        "normalized",
        [[len(a & b) * (scale // (len(a) + len(b))) for b in sets] for a in sets],
    )
    yield "tokens", [[min(len(a), len(b)) for b in rows] for a in rows]
    yield "distinct", [[min(len(a), len(b)) for b in sets] for a in sets]
    yield "product", [[len(a) * len(b) for b in sets] for a in sets]
    moved = scramble_words(name, rows)
    yield "redistributed", [[len(a & b) for b in moved] for a in moved]


def scores(
    matrix: Table, i: int, counts: tuple[int, ...] = COUNTS
) -> tuple[list[int], list[int]]:
    """For each gap, count gains at exact distances and changes across the gap."""
    rest = [j for j in range(len(matrix)) if i != j]
    weights = [c - counts[-1] for c in counts[:-1]]
    drops = [a - b for a, b in pairwise(counts)]
    n = len(rest)
    gains = []
    net = []
    for gap in range(1, n):
        gain = loss = 0
        for d, weight in enumerate(weights, 1):
            if gap >= d:
                gain += weight * matrix[i][rest[gap - d]]
            if n - gap >= d:
                gain += weight * matrix[i][rest[gap + d - 1]]
            for j in range(max(0, gap - d), min(n - d, gap)):
                loss += drops[d - 1] * matrix[rest[j]][rest[j + d]]
        gains.append(gain)
        net.append(gain - loss)
    return gains, net


class Credit(NamedTuple):
    """Tied exact placements and pairwise comparisons in a single trial."""

    exact: Fraction
    pair: Fraction

    @classmethod
    def measure(cls, values: list[int], truth: int) -> Credit:
        """Compare with every rival. The true position itself earns no vote."""
        top = max(values)
        correct = values[truth]
        wins = sum(v < correct for v in values)
        ties = values.count(correct) - 1
        return cls(
            Fraction(int(top == correct), values.count(top)),
            Fraction(2 * wins + ties, 2 * (len(values) - 1)),
        )


def check(source: str, split: str) -> None:
    """Show matched changes with and without charging the displaced links."""
    results: dict[str, list[tuple[str, Credit, Credit]]] = defaultdict(list)
    for name, article in articles(split, source):
        if len(article) < 4:
            continue
        for rule, matrix in tables(name, article):
            for i in range(1, len(article) - 1):
                raw, net = scores(matrix, i)
                results[rule].append(
                    (name, Credit.measure(raw, i - 1), Credit.measure(net, i - 1))
                )
    print(
        source,
        split,
        "N exact-before after pair-before after gains losses documents + = -",
    )
    for label, entries in results.items():
        by_doc: dict[str, Fraction] = defaultdict(Fraction)
        wins = losses = 0
        for doc, before, after in entries:
            wins += after.exact > before.exact
            losses += after.exact < before.exact
            by_doc[doc] += after.exact - before.exact
        print(
            label,
            len(entries),
            f"{100 * fmean(a.exact for _, a, _ in entries):.2f}",
            f"{100 * fmean(b.exact for _, _, b in entries):.2f}",
            f"{100 * fmean(a.pair for _, a, _ in entries):.2f}",
            f"{100 * fmean(b.pair for _, _, b in entries):.2f}",
            wins,
            losses,
            len(by_doc),
            sum(x > 0 for x in by_doc.values()),
            sum(x == 0 for x in by_doc.values()),
            sum(x < 0 for x in by_doc.values()),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", action="store_true", help="Rescan WikiText training"
    )
    args = parser.parse_args()
    if args.verify:
        totals = [0] * len(COUNTS)
        for _, paragraphs in articles("train"):
            observe(list(map(set, paragraphs)), totals)
        if tuple(totals) != COUNTS:
            raise ValueError(f"Unexpected WikiText training counts {totals}")
        print("Training counts verified", totals, flush=True)
    for corpus in ("wiki", "brown"):
        check(corpus, "test")
