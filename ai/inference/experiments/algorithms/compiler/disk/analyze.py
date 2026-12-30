"""Summarize sampled rank reads in paired question batches."""

from __future__ import annotations

import csv
import sys
from itertools import product
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval

BATCHES = ("single", "random", "subject")
RANKS = ("global", "local")
PHASES = ("evicted", "cached", "repeated")
METHODS = ("mmap", "pread")


def analyze(path: Path) -> None:
    """Validate the reads and compare time per question in each paired block."""
    rows: dict[tuple[str, str, str, str], dict[int, float]] = {
        x: {} for x in product(BATCHES, RANKS, PHASES, METHODS)
    }
    pages: dict[tuple[str, str], list[int]] = {x: [] for x in product(BATCHES, RANKS)}
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            trial = int(row["trial"])
            batch, rank = row["batch"], row["rank"]
            phase, method = row["phase"], row["method"]
            size = int(row["pages"])
            expected = 4096 * size if phase == "evicted" else 0
            data = rows[(batch, rank, phase, method)]
            if trial in data or int(row["read_bytes"]) != expected:
                raise ValueError(row)
            data[trial] = int(row["elapsed_ns"]) / int(row["queries"])
            if phase == "evicted" and method == "mmap":
                pages[(batch, rank)].append(size)

    trials = range(32)
    if any(set(data) != set(trials) for data in rows.values()):
        raise ValueError("Missing block")
    print("batch rank phase pages mmap_ns pread_ns median_mmap/pread lower upper")
    for batch, rank, phase in product(BATCHES, RANKS, PHASES):
        first, second = (rows[(batch, rank, phase, m)] for m in METHODS)
        ratios = [first[t] / second[t] for t in trials]
        print(
            batch,
            rank,
            phase,
            median(pages[(batch, rank)]),
            round(median(first.values()), 2),
            round(median(second.values()), 2),
            *(round(r, 4) for r in (median(ratios), *interval(ratios, len(rows)))),
        )

    print("batch method phase median_global/local lower upper")
    for batch, method, phase in product(BATCHES, METHODS, PHASES):
        first, second = (rows[(batch, r, phase, method)] for r in RANKS)
        ratios = [first[t] / second[t] for t in trials]
        print(
            batch,
            method,
            phase,
            *(round(r, 4) for r in (median(ratios), *interval(ratios, len(rows)))),
        )


if __name__ == "__main__":
    analyze(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("trials.csv")
    )
