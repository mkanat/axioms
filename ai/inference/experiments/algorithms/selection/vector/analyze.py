"""Summarize paired time ratios across core counts, input sizes and setup costs."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

SIZES = {
    "held": 3000,
    "implied": 3000,
    "word65": 65536,
    "word262": 262144,
    "all": 756915,
    "dense3": 3000,
    "dense262": 262144,
}
JOBS = [
    (name, t) for t in (1, 4, 16) for name in ("Search", "Scalar", "Auto", "AVX512")
]


def summarize(path: Path) -> None:
    """Compare each pair of methods and thread counts in all 48 blocks."""
    groups: dict[tuple[str, int], dict[tuple[str, int], tuple[int, int]]] = defaultdict(
        dict
    )
    with path.open(encoding="utf-8", newline="") as source:
        reader: csv.DictReader[str] = csv.DictReader(source)
        fixed = reader.fieldnames is not None and "index_ns" in reader.fieldnames
        jobs = (
            [(name, 16) for name in ("Search", "AVX512", "Matrix")] if fixed else JOBS
        )
        for row in reader:
            name = row["suite"]
            block = int(row["block"])
            key = (row["method"], int(row.get("threads", 16)))
            runs = groups[(name, block)]
            if key in runs or int(row["count"]) != SIZES[name] or not 0 <= block < 48:
                raise ValueError(row)
            run = int(row["run_ns"])
            setup = int(row["graph_ns"]) + (
                int(row["index_ns"])
                if fixed
                else (0 if row["method"] == "Search" else int(row["rows_ns"]))
            )
            runs[key] = (run, run + setup)
    comparisons = len(SIZES) * len(jobs) * (len(jobs) - 1)
    print("suite,phase,left,right,left_ms,right_ms,ratio,lower,upper")
    for name in SIZES:
        blocks = [groups[(name, b)] for b in range(48)]
        if any(set(r) != set(jobs) for r in blocks):
            raise ValueError(name)
        for phase, label in enumerate(("reuse", "fresh")):
            for a, b in combinations(jobs, 2):
                left = [r[a][phase] / 1e6 for r in blocks]
                right = [r[b][phase] / 1e6 for r in blocks]
                ratios = [x / y for x, y in zip(left, right, strict=True)]
                values = [
                    median(left),
                    median(right),
                    median(ratios),
                    *interval(ratios, comparisons),
                ]
                print(
                    name,
                    label,
                    f"{a[0]}{a[1]}",
                    f"{b[0]}{b[1]}",
                    *(f"{x:.5f}" for x in values),
                    sep=",",
                )


if __name__ == "__main__":
    summarize(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
