"""Report median times and paired speedups for the graph update experiment."""

from __future__ import annotations

import csv
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval


def report() -> None:
    """Check block coverage before reporting results for each edit."""
    with Path(__file__).with_name("results.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    print("shape edit scan_ms full_ms local_ms full_kB new_kB peak_MiB speedup [95%]")
    for shape in ("many", "giant"):
        for edit in ("flip", "delete", "append", "bridge", "split_tie"):
            sample = [r for r in rows if r["shape"] == shape and r["edit"] == edit]
            if [int(r["block"]) for r in sample] != list(range(32)):
                raise ValueError((shape, edit))
            ratios = [int(r["full_ns"]) / int(r["local_ns"]) for r in sample]
            times = [
                median(int(r[k]) for r in sample) / 1e6
                for k in ("scan_ns", "full_ns", "local_ns")
            ]
            sizes = [
                median(int(r[k]) for r in sample) / 1000
                for k in ("full_bytes", "new_bytes")
            ]
            peak = max(int(r["peak_kib"]) for r in sample) / 1024
            low, high = interval(ratios, 10)
            print(
                shape,
                edit,
                *(f"{t:.4f}" for t in times),
                *(f"{s:.2f}" for s in sizes),
                f"{peak:.1f}",
                f"{median(ratios):.2f} [{low:.2f}, {high:.2f}]",
            )


if __name__ == "__main__":
    report()
