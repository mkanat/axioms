"""Summarize the exact per-archive measurements for one or more lists."""

from __future__ import annotations

import csv
import operator
import sys
from itertools import groupby

type Row = dict[str, str]


def size(row: Row) -> int:
    """Return the length of this archive."""
    return int(row["total_bytes"])


def summarize() -> None:
    """Print one row for each set of tested candidates."""
    reader = csv.DictReader(sys.stdin)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    cols = [
        "k",
        "grouping",
        "method",
        "label_bytes",
        "rule_bytes",
        "parameter_bytes",
        "errors",
        "constant",
        "sum",
        "xor",
        "line",
    ]
    writer.writerow(
        ["input", "packed", "baseline", "one_family", "mixed", "final", *cols]
    )
    for name, candidates in groupby(reader, key=operator.itemgetter("input")):
        rows = list(candidates)
        if len(rows) != 45:
            raise ValueError(name)
        best = min(rows, key=size)
        n = int(best["n"])
        packed = 10 + (n * (n - 1) + 3) // 4
        global_rule = min(size(r) for r in rows if r["k"] == "1")
        shared = min(size(r) for r in rows if r["method"] != "mixed")
        mixed = min(size(r) for r in rows if r["method"] == "mixed")
        chosen = [best[c] for c in cols]
        if packed <= size(best):
            chosen = ["0", "none", "packed", *(["0"] * (len(cols) - 3))]
        writer.writerow(
            [
                name,
                packed,
                min(global_rule, packed),
                min(shared, packed),
                mixed,
                min(size(best), packed),
                *chosen,
            ]
        )


if __name__ == "__main__":
    summarize()
