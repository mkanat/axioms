"""Check complete paired readings and summarize ranks encoded in blocks."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

METHODS = ("dense", "local", "shared", "bitmap")
TESTS = 11 * 3 * 6


def report(path: Path) -> None:
    """Print bytes, times per lookup in nanoseconds and paired ratios."""
    rows = {}
    sizes: dict[str, tuple[int, ...]] = {}
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            name = row["case"]
            key = name, int(row["kind"]), int(row["block"])
            size = tuple(int(row[k + "_bytes"]) for k in (*METHODS, "packed"))
            if key in rows or sizes.setdefault(name, size) != size:
                raise ValueError(key)
            rows[key] = {k: int(row[k + "_ns"]) / 32768 for k in METHODS}
    if len(sizes) != 11 or len(rows) != 11 * 3 * 24:
        raise ValueError("incomplete record")
    print("bytes in order", *METHODS, "packed")
    for name, size in sizes.items():
        print(name, *size)
        for kind in range(3):
            batch = [rows[(name, kind, block)] for block in range(1, 25)]
            print(
                name,
                kind,
                "ns",
                *(f"{median(r[k] for r in batch):.3f}" for k in METHODS),
            )
            for a, b in combinations(METHODS, 2):
                ratios = [r[b] / r[a] for r in batch]
                low, high = interval(ratios, TESTS)
                print(
                    name,
                    kind,
                    f"{b}/{a}",
                    f"{median(ratios):.3f} [{low:.3f}, {high:.3f}]",
                )


if __name__ == "__main__":
    report(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
