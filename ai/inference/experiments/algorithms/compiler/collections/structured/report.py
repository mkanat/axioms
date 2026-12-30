"""Report medians and simultaneous intervals for grid lookups."""

from __future__ import annotations

import csv
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval


def report() -> None:
    """Print milliseconds for compilation and nanoseconds per comparison."""
    with Path(__file__).with_name("results.csv").open(encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    for n in (1024, 4096, 1048576):
        part = [row for row in records if int(row["entities"]) == n]
        if [int(x["block"]) for x in part] != list(range(32)):
            raise ValueError("missing trials")
        print(n)
        for field in ("decode_ns", "recognize_ns", "coordinates_ns", "rank_ns"):
            divisor = 10**6 if field in {"decode_ns", "recognize_ns"} else 65536
            print(field, median(int(x[field]) for x in part) / divisor)
        if n < 1048576:
            ratios = [int(x["rank_ns"]) / int(x["coordinates_ns"]) for x in part]
            print("rank/coordinates", median(ratios), interval(ratios, 2))


if __name__ == "__main__":
    report()
