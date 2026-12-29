"""Check the scale inputs and print medians for the fixed capacity trials."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

# Decisions, observed pairs, groups, distinct directed edges, list entries, queries.
EXPECTED = {
    "chain": (999999, 1000000, 1000000, 999999, 0, 2),
    "words": (5689324, 4953784, 4454404, 5189944, 0, 492000),
    "lists": (5689324, 4953784, 4454404, 5189944, 6325152, 492000),
}


def analyze(path: Path) -> None:
    """Compare the two word methods within the same blocks."""
    blocks: dict[int, dict[str, tuple[int, ...]]] = {i: {} for i in range(48)}
    with path.open(encoding="utf-8", newline="") as f:
        for block, order, method, *fields in list(csv.reader(f))[1:]:
            runs = blocks[int(block)]
            data = tuple(map(int, fields))
            if (
                method in runs
                or int(order) != len(runs)
                or data[:6] != EXPECTED[method]
            ):
                raise ValueError((block, order, method, data))
            runs[method] = data[6:]
    if any(runs.keys() != EXPECTED.keys() for runs in blocks.values()):
        raise ValueError("Incomplete run")
    print(
        "method, graph ms, additional build ms, query ms, total ms, median and max peak MiB"
    )
    for method in EXPECTED:
        rows = [runs[method] for runs in blocks.values()]
        print(
            method,
            *(round(median(row[k] for row in rows) / 1e6, 4) for k in range(3)),
            round(median(sum(row[:3]) for row in rows) / 1e6, 4),
            median(row[3] for row in rows) / 1024,
            max(row[3] for row in rows) / 1024,
        )
    for mode in (slice(0, 3), slice(2, 3)):
        ratios = [
            sum(runs["words"][mode]) / sum(runs["lists"][mode])
            for runs in blocks.values()
        ]
        print(
            "search/lists",
            median(ratios),
            interval(ratios, 2),
            sum(x < 1 for x in ratios),
            "search wins",
        )


if __name__ == "__main__":
    analyze(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
