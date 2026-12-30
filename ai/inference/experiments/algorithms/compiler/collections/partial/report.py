"""Validate the saved paired trials and print ratios against the uncompressed baseline."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

LAYOUTS = ("base", "strict", "merge", "two", "tag")


def report(root: Path) -> None:
    """Use simultaneous intervals for four alternatives at each scale."""
    with (root / "times.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    times = {
        (int(r["copies"]), r["mode"], int(r["block"])): int(r["query_ns"]) for r in rows
    }
    if len(rows) != len(times) or len(rows) != 32 * 3 * len(LAYOUTS):
        raise ValueError("Missing or doubled records")
    for copies, layouts in (
        (1, LAYOUTS),
        (164, LAYOUTS),
        (1, ("base16", "strict16", "merge16", "two16", "reference32")),
    ):
        for layout in layouts:
            ns = [times[(copies, layout, i)] for i in range(32)]
            ratios = [t / times[(copies, layouts[0], i)] for i, t in enumerate(ns)]
            print(
                copies,
                layout,
                round(median(ns) / 1e6, 3),
                *(round(x, 3) for x in (median(ratios), *interval(ratios, 12))),
            )


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
