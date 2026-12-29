"""Reproduce paired median ratios for the 48-block closure experiment."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

COSTS = {
    "build": ("build_ns",),
    "lookup": ("lookup_ns",),
    "resident": ("encode_ns", "lookup_ns"),
    "fresh": ("prepare_ns", "build_ns", "encode_ns", "lookup_ns"),
}


def report(path: Path) -> None:
    """Output median CPU and GPU milliseconds, then ratio with simultaneous interval."""
    with path.open(encoding="utf8") as file:
        rows = list(csv.DictReader(file))
    index = {
        (row["suite"], int(row["queries"]), int(row["block"]), row["backend"]): row
        for row in rows
    }
    if len(rows) != len(index) or len(index) != 48 * 8:
        raise ValueError(
            "Expected two devices at both batch sizes for both suites in all 48 blocks"
        )
    for suite in ["words", "dense"]:
        for n in [3000, 262144]:
            pairs = [
                tuple(index[(suite, n, b, d)] for d in ("CPU", "GPU"))
                for b in range(48)
            ]
            for x, y in pairs:
                for field in (
                    "seed",
                    "vertices",
                    "levels",
                    "prepare_ns",
                    "encode_ns",
                    "first",
                    "tie",
                    "second",
                    "open",
                ):
                    if x[field] != y[field]:
                        raise ValueError((suite, n, field))
            print(
                suite,
                n,
                "prep",
                median(int(p[0]["prepare_ns"]) for p in pairs) / 1e6,
                "encode",
                median(int(p[0]["encode_ns"]) for p in pairs) / 1e6,
            )
            for name, columns in COSTS.items():
                if name == "build" and n != 3000:
                    continue
                costs = [
                    [sum(int(p[d][col]) for col in columns) / 1e6 for p in pairs]
                    for d in [0, 1]
                ]
                cpu, gpu = costs
                ratios = sorted(c / g for c, g in zip(cpu, gpu, strict=True))
                print(
                    f"{name:10} {median(cpu):.4f}  {median(gpu):.4f}  {median(ratios):.4f} [{ratios[13]:.4f}, {ratios[-14]:.4f}]"
                )


if __name__ == "__main__":
    report(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
