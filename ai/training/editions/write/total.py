"""Sum repeated directions and show the sign of paired differences separately."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def total(path: Path, *, omit: str | None = None) -> None:
    """Combine like tasks and retain denominators separately from scores."""
    bins: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        columns = tuple(reader.fieldnames or ())
        change = "change" in columns
        labels = (
            ("change", "group", "method")
            if change
            else ("cut", "method")
            if "cut" in columns
            else ("method",)
        )
        columns = columns[len(labels) + 1 :]
        for row in reader:
            if omit and omit in row[next(iter(row))]:
                continue
            out = bins[tuple(row[k] for k in labels)]
            for field in columns:
                out[field] += int(row[field])
            if "wins" in row and row["method"] != "available":
                gain = int(row["wins"]) - int(row["losses"])
                out["directions_up"] += gain > 0
                out["directions_down"] += gain < 0
    if "wins" in columns:
        columns += ("directions_up", "directions_down")
    print(*labels, *columns, sep="\t")
    for key, t in bins.items():
        print(*key, *(t[n] for n in columns), sep="\t")


if __name__ == "__main__":
    from pathlib import Path as File

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=File)
    p.add_argument("--omit")
    args = p.parse_args()
    total(args.path, omit=args.omit)
