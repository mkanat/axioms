"""Summarize the fixed pair-index experiments, pairing methods within blocks."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval
from ai.inference.experiments.algorithms.compiler.pairs.reader import COUNT, METHODS

ROOT = Path(__file__).parent
REPS = 40
METRICS = ("first_ns", "hits_ns", "misses_ns")
TESTS = (len(METHODS) - 1) * len(METRICS) * 4


def summarize(path: Path, batch: int) -> None:
    """Validate complete rows and print simultaneous intervals relative to degree."""
    data: dict[str, dict[int, tuple[int, ...]]] = {method: {} for method in METHODS}
    sizes: dict[str, int] = {}
    builds: dict[str, dict[int, int]] = {method: {} for method in METHODS}
    with path.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            name = row["method"]
            block = int(row["block"])
            if "bytes" in row:
                size = int(row["bytes"])
                if sizes.setdefault(name, size) != size:
                    raise ValueError("Layout changed between blocks")
            if row.get("phase") == "build":
                if block in builds[name]:
                    raise ValueError("Duplicate build")
                builds[name][block] = int(row["build_ns"])
                continue
            if block in data[name]:
                raise ValueError("Duplicate timing")
            data[name][block] = tuple(int(row[metric]) for metric in METRICS)
    print(path.name)
    for name, values in data.items():
        if set(values) != set(range(REPS)):
            raise ValueError("Missing block")
        if sizes:
            if set(builds[name]) != set(range(6)):
                raise ValueError("Missing build")
            print(
                f"{name} {sizes[name] / 1e6:.2f} MB {median(builds[name].values()) / 1e6:.1f} ms"
            )
        for k, key in enumerate(METRICS):
            result = median(row[k] for row in values.values()) / (
                1000 if k == 0 else batch
            )
            ratios = [
                row[k] / data["degree"][block][k] for block, row in values.items()
            ]
            low, high = interval(ratios, TESTS)
            print(
                f"{name} {key if k else 'first_us'} {result:.1f} {median(ratios):.3f} [{low:.3f}, {high:.3f}]"
            )


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    for record in ("words", "hubs"):
        summarize(folder / f"{record}.csv", 32768)
        summarize(folder / f"{record}_python.csv", COUNT)
