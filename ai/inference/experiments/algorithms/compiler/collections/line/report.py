"""Check trial pairing and display conversion costs and query throughput."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval


def summarize(path: Path) -> None:
    """Compare the four paired query contrasts within the two input sizes."""
    data = {}
    with path.open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file):
            key = (int(r["entities"]), int(r["block"]), r["method"])
            if key in data:
                raise ValueError(key)
            data[key] = tuple(int(r[s]) for s in ("bytes", "queries", "ties", "ns"))
    for size in (6119, 1048576):
        results: dict[str, list[float]] = {}
        methods = ["tie_check", "pos32", "packed"]
        if size == 6119:
            methods.extend(["rank_check", "pairs"])
        reference: list[int] = []
        for name in methods:
            batch = [data.pop((size, i, name)) for i in range(24)]
            if len({r[0] for r in batch}) != 1 or any(r[-1] <= 0 for r in batch):
                raise ValueError(name)
            if name.endswith("_check"):
                if any(r[1] or r[2] for r in batch):
                    raise ValueError(name)
                print(
                    size,
                    name,
                    batch[0][0],
                    f"{median(r[-1] for r in batch) / 1e6:.3f} ms",
                )
                continue
            ties = [r[2] for r in batch]
            if (
                any(r[1] != 65536 for r in batch)
                or min(ties) < 16384
                or (reference and ties != reference)
            ):
                raise ValueError(name)
            reference = ties
            results[name] = [r[3] / r[1] for r in batch]
            print(size, name, batch[0][0], f"{median(results[name]):.3f} ns/question")
        for a, b in combinations(results, 2):
            ratios = [x / y for x, y in zip(results[a], results[b], strict=True)]
            lo, hi = interval(ratios, 8)
            print(f"{a}/{b} {median(ratios):.3f} [{lo:.3f}, {hi:.3f}]")
    if data:
        raise ValueError("unexpected trials")


if __name__ == "__main__":
    summarize(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("results.csv")
    )
