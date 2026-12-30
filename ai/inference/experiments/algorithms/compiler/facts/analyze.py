"""Check the recorded blocks and compare the index timings in pairs."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

METHODS = ("csr", "groups", "compact")
SHAPES = {
    "copies": ("tiny", "large", "cross"),
    "striped": ("tiny", "large", "cross"),
    "joined": ("joined",),
}
EXPECTED = {
    "tiny": (8192, 3, 2),
    "large": (16, 5943, 34419),
    "cross": (16, 11886, 68838),
    "joined": (1, 1003516, 5696539),
}


def analyze(path: Path) -> None:
    """Print timings in milliseconds for builds, nanoseconds for individual requests."""
    values: dict[tuple[str, str, str], dict[int, float]] = {}
    sizes: dict[tuple[str, str], int] = {}
    peak = 0
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            shape, block, method, request = (
                row["shape"],
                int(row["block"]),
                row["method"],
                row["request"],
            )
            counts = tuple(int(row[k]) for k in ("queries", "entities", "facts"))
            key = shape, request, method
            series = values.setdefault(key, {})
            if (
                method not in METHODS
                or request not in SHAPES[shape]
                or counts != EXPECTED[request]
                or block in series
            ):
                raise ValueError(row)
            series[block] = int(row["query_ns"]) / counts[0]
            if request == SHAPES[shape][0]:
                values.setdefault((shape, "build", method), {})[block] = (
                    int(row["build_ns"]) / 1e6
                )
                if method != "csr":
                    values.setdefault((shape, "counts", method), {})[block] = int(
                        row["plan_ns"]
                    ) / int(row["plan_queries"])
            size = int(row["bytes"])
            if sizes.setdefault((shape, method), size) != size:
                raise ValueError(row)
            peak = max(peak, int(row["peak_kib"]))
    print("Peak MiB", peak / 1024)
    print("Index bytes", sizes)
    for shape, requests in SHAPES.items():
        for req in ("build", *requests, "counts"):
            medians = []
            ratios = []
            for method in METHODS:
                if method == "csr" and req == "counts":
                    continue
                data = values[(shape, req, method)]
                if set(data) != set(range(32)):
                    raise ValueError(shape, req, method)
                medians.append(round(median(data.values()), 4))
                if method != "compact" and req != "counts":
                    paired = [
                        t / values[(shape, req, "compact")][i] for i, t in data.items()
                    ]
                    ratios.append(
                        tuple(
                            round(x, 3) for x in (median(paired), *interval(paired, 20))
                        )
                    )
            print(shape, req, medians, ratios)


if __name__ == "__main__":
    analyze(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
