"""Summarize per-block medians and simultaneous ratios for immutable labels."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval
from ai.inference.experiments.algorithms.compiler.labels.measure import (
    BLOCKS,
    METHODS,
    SAMPLE,
)


def summarize(path: Path, count: int) -> None:
    """Compare all eight methods within a matching input and block."""
    rows: dict[tuple[int, str], dict[str, str]] = {}
    with path.open(encoding="ascii", newline="") as f:
        for r in csv.DictReader(f):
            k = int(r["block"]), r["method"]
            if k in rows:
                raise ValueError(k)
            rows[k] = r
    if set(rows) != {(i, m) for m in METHODS for i in range(count)}:
        raise ValueError(path)
    for field in list(next(iter(rows.values())))[2:]:
        values = {m: [int(rows[(i, m)][field]) for i in range(count)] for m in METHODS}
        scale = {"build_ns": 1e6, "peak_kib": 1024, "bytes": 1e6, "fresh_ns": 1e3}.get(
            field, SAMPLE
        )
        print(
            field,
            {
                m: round((max(v) if field == "peak_kib" else median(v)) / scale, 3)
                for m, v in values.items()
            },
        )
        if field.endswith("_ns"):
            for first, second in combinations(METHODS, 2):
                ratios = [
                    a / b for a, b in zip(values[first], values[second], strict=True)
                ]
                lo, hi = interval(ratios, 224)
                print(f"{first}/{second} {median(ratios):.3f} [{lo:.3f}, {hi:.3f}]")


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    summarize(root / "build.csv", 24)
    summarize(root / "query.csv", BLOCKS)
