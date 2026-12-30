"""Summarize build and lookup costs on connected comparison graphs."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

SHAPES = (
    "chain",
    "lanes",
    "grid",
    "ribbon",
    "tree",
    "diamonds",
    "shallow",
    "butterfly",
)
METHODS = ("search", "one", "two", "ranges")
BLOCKS = 24
COMPARISONS = 2 * len(SHAPES) * len(list(combinations(METHODS, 2)))


def report(path: Path) -> None:
    """Show medians and paired ratio intervals for every timing comparison."""
    rows: dict[tuple[str, str, int], dict[str, int]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = row.pop("graph"), row.pop("method"), int(row.pop("block"))
            if key in rows:
                raise ValueError(f"duplicate trial {key}")
            rows[key] = {k: int(v) for k, v in row.items()}
    if len(rows) != len(SHAPES) * len(METHODS) * BLOCKS:
        raise ValueError("Unexpected number of trials")
    for shape in SHAPES:
        print(shape, "median build and query ms, expanded, bytes, complete rows")
        for i in range(BLOCKS):
            for col in ("batch", "hits", "groups", "arrows"):
                if len({rows[(shape, m, i)][col] for m in METHODS}) != 1:
                    raise ValueError(f"unpaired input {shape} {col} {i}")
        for m in METHODS:
            values = [rows[(shape, m, i)] for i in range(BLOCKS)]
            print(
                m,
                *(
                    round(median(r[k] for r in values) / 1e6, 6)
                    for k in ("build_ns", "query_ns")
                ),
                median(r["expanded"] for r in values),
                values[0]["bytes"],
                values[0]["complete_rows"],
            )
        for a, b in combinations(METHODS, 2):
            for setup in (False, True):
                times = {
                    m: [
                        rows[(shape, m, i)]["query_ns"]
                        + (rows[(shape, m, i)]["build_ns"] if setup else 0)
                        for i in range(BLOCKS)
                    ]
                    for m in (a, b)
                }
                ratios = [x / y for x, y in zip(times[a], times[b], strict=True)]
                low, high = interval(ratios, COMPARISONS)
                print(
                    f"{a}/{b}",
                    "total" if setup else "query",
                    f"{median(ratios):.5g} [{low:.5g}, {high:.5g}]",
                )


if __name__ == "__main__":
    report(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
