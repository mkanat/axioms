"""Compare equivalent complete-Entity indexes on identical query batches."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

SHAPES = {
    "strict": ("pairs", "pairs_packed", "rows", "rows_packed"),
    "ties": ("pairs", "rows"),
    "blocks": ("pairs", "pairs_packed", "rows", "class_pairs", "class_rows"),
    "million": ("class_pairs", "class_rows"),
}
# Two builds and two query distributions.
COMPARISONS = 4 * sum(len(list(combinations(names, 2))) for names in SHAPES.values())


def report(path: Path) -> None:
    """Check every recorded pair and report median speed ratios."""
    rows = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (
                row.pop("shape"),
                int(row.pop("one_subject")),
                row.pop("method"),
                int(row.pop("block")),
            )
            if key in rows:
                raise ValueError(key)
            rows[key] = {k: int(v) for k, v in row.items()}
    for shape, methods in SHAPES.items():
        for fixed in (0, 1):
            print(shape, "one subject" if fixed else "random subjects")
            times: dict[str, list[float]] = {}
            reference: list[int] = []
            for method in methods:
                batch = [rows.pop((shape, fixed, method, i)) for i in range(24)]
                if method == methods[0]:
                    reference = [r["ties"] for r in batch]
                if (
                    any(r["queries"] != 65536 for r in batch)
                    or [r["ties"] for r in batch] != reference
                ):
                    raise ValueError("Mismatched queries")
                times[method] = [r["ns"] / r["queries"] for r in batch]
                print(
                    method, batch[0]["bytes"], f"bytes, {median(times[method]):.2f} ns"
                )
            for a, b in combinations(methods, 2):
                ratios = [x / y for x, y in zip(times[a], times[b], strict=True)]
                lo, hi = interval(ratios, COMPARISONS)
                print(f"{a}/{b}: {median(ratios):.3f} [{lo:.3f}, {hi:.3f}]")
    if rows:
        raise ValueError("Unexpected trials")


if __name__ == "__main__":
    report(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
