"""Check hierarchy timings and report paired median time ratios."""

from __future__ import annotations

import csv
from itertools import combinations, product
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval


def report(path: Path) -> None:
    """Compare layouts within the same family and batch."""
    methods = ("segment", "blocks", "formula")
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 24 * 3 * 4:
        raise ValueError("Unexpected trial count")
    for family, kind in product(("comb", "balanced"), ("individual", "disjoint")):
        batch = [r for r in rows if r["family"] == family and r["kind"] == kind]
        times: dict[str, list[float]] = {}
        for block in range(24):
            runs = [r for r in batch if int(r["block"]) == block]
            checks = {
                tuple(int(r[k]) for k in ("first", "tie", "second", "open"))
                for r in runs
            }
            if len(checks) != 1 or sum(next(iter(checks))) != 32768:
                raise ValueError("Inconsistent answers")
        print(family, kind)
        for name in methods:
            records = [r for r in batch if r["method"] == name]
            if [int(r["block"]) for r in records] != list(range(24)):
                raise ValueError("Incomplete blocks")
            times[name] = [int(r["ns"]) / 32768 for r in records]
            print(name, records[0]["bytes"], round(median(times[name]), 2))
        for x, y in combinations(methods, 2):
            ratios = [a / b for a, b in zip(times[x], times[y], strict=True)]
            print(x, y, *(round(z, 3) for z in (median(ratios), *interval(ratios, 12))))


if __name__ == "__main__":
    report(Path(__file__).with_name("trials.csv"))
