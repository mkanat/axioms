"""Sum the additional study tables and count the directions with either net sign."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


def compare(
    path: Path, metric: str | None, baseline: str | None, contrast: str | None
) -> None:
    """Combine numeric columns after the last identifying label."""
    table: dict[tuple[str, ...], dict[str, dict[str, int]]] = defaultdict(dict)
    with path.open(encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        j = max(
            header.index(k)
            for k in ("method", "writer", "second", "condition", "decision")
            if k in header
        )
        labels = header[1 : j + 1]
        values = header[j + 1 :]
        for row in reader:
            group = table[tuple(row[1 : j + 1])]
            if row[0] in group:
                raise ValueError("Direction repeated in the same panel")
            group[row[0]] = {
                k: int(v) for k, v in zip(values, row[j + 1 :], strict=True)
            }
    if (metric is None) != (baseline is None and contrast is None) or (
        baseline is not None and contrast is not None
    ):
        raise ValueError(
            "Supply a metric and either a baseline method or another column"
        )
    added = ["up", "down", "tie"] if metric is not None else []
    print(*labels, *values, *added, sep="\t")
    for key, data in table.items():
        total: Counter[str] = Counter()
        for direction, item in data.items():
            total.update(item)
            if metric is not None:
                if baseline is None:
                    other = item[str(contrast)]
                else:
                    other = table[(*key[:-1], baseline)][direction][metric]
                total["up"] += item[metric] > other
                total["down"] += item[metric] < other
                total["tie"] += item[metric] == other
        print(*key, *(total[k] for k in values + added), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--metric")
    parser.add_argument("--baseline")
    parser.add_argument("--contrast")
    args = parser.parse_args()
    compare(args.table, args.metric, args.baseline, args.contrast)
