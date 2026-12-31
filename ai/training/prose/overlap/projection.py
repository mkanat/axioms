"""Count exact projected posting visits before attempting expensive gapped queries."""

from __future__ import annotations

from itertools import combinations

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import CUT


def summary(name: str, values: list[int]) -> None:
    """Give the lower median, 90th percentile, maximum and total projected work."""
    ordered = sorted(values)
    n = len(values)
    print(
        name,
        n,
        ordered[(n - 1) // 2],
        ordered[(n - 1) * 9 // 10],
        ordered[-1],
        sum(values),
    )


def report() -> None:
    """Check all selected openings without reading a single training position."""
    counts = numbers(ROOT / "links" / "index" / "counts")
    pairs = [(i, j) for i, j in combinations(range(5), 2) if j - i > 1]
    per_pair = []
    per_opening = []
    known_three = []
    for cut in read(CUT, ROOT / "prose" / "overlap" / "pairs" / "dev" / "cuts"):
        sizes = [
            counts[x + 1] - counts[x] if x + 1 < len(counts) else 0 for x in cut[-5:]
        ]
        trials = [min(sizes[i], sizes[j]) for i, j in pairs]
        per_pair.extend(trials)
        per_opening.append(sum(trials))
        known_three.append(min(sizes[0], sizes[2], sizes[4]))
    print("query n median p90 max projected")
    summary("two_known", per_pair)
    summary("six_queries", per_opening)
    summary("three_known", known_three)


if __name__ == "__main__":
    report()
