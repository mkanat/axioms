"""Verify the combination trials and report all paired comparisons as CSV."""

from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
from typing import NamedTuple

from ai.inference.experiments.algorithms.analyze import interval, sign_test

# Use the recorded design, independent of any changes to the timing harness.
BLOCKS = 48
DATA = Path(os.environ.get("INFERENCE_RESULTS", Path(__file__).parent))
DESIGN = {
    "dense_pairs": dict.fromkeys(
        ("one", "batch"), ("Ideals", "Matching", "Cross", "Indexed")
    ),
    "word_pairs": dict.fromkeys(
        ("shared", "random"), ("Ideals", "Matching", "Agreement", "Cross")
    ),
    "agreement": dict.fromkeys(
        ("direct", "reverse", "half", "opposed"), ("Linear", "Forward", "Both")
    ),
    "cancellation": {
        "wrapped": ("Ideals", "Cancellation"),
        "plain": ("Ideals", "Cancellation"),
        "regrouped": ("Linear", "Cancellation"),
        "late_miss": ("Linear", "Cancellation", "Retain"),
    },
    "composed": dict.fromkeys(
        ("all", "half", "none"), ("Linear", "Agreement", "Cancel", "Together")
    ),
    "elimination": dict.fromkeys(
        ("chain4", "chain7", "mixed", "partial"), ("Hybrid", "Elimination")
    ),
    "marks": dict.fromkeys(("all", "quarter", "none"), ("Hybrid", "Cached", "Marks")),
    "triangle": dict.fromkeys(
        ("balanced", "varied", "partial"), ("Hybrid", "Triangle")
    ),
}


class Trial(NamedTuple):
    """One setup and all its queries."""

    case: tuple[str, str, int]
    order: int
    ms: float
    masks: str


type Key = tuple[str, str, str, str]
type Group = dict[tuple[str, str], list[Trial]]


def read(name: str) -> Group:
    """Reject missing trials, incomparable pairs and inconsistent answers."""
    index: dict[tuple[str, int], dict[str, Trial]] = defaultdict(dict)
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            group = index[(row["suite"], int(row["block"]))]
            method, masks = row["method"], row["masks"]
            n = int(row["queries"])
            elapsed = (int(row["setup_ns"]) + int(row["query_ns"])) / 1e6
            if method in group or elapsed <= 0 or n < 1:
                raise ValueError(row)
            if not masks and name == "elimination" and n == 1:
                elapsed = 250
            elif len(masks) != n or set(masks) - set("1234567"):
                raise ValueError(row)
            group[method] = Trial(
                (row["seed"], row["facts"], n), int(row["order"]), elapsed, masks
            )
    result: Group = defaultdict(list)
    for suite, methods in DESIGN[name].items():
        for i in range(BLOCKS):
            group = index.pop((suite, i))
            if (
                set(group) != set(methods)
                or {t.order for t in group.values()} != set(range(len(methods)))
                or len({t.case for t in group.values()}) != 1
                or len({t.masks for t in group.values() if t.masks}) != 1
            ):
                raise ValueError((name, suite, i))
            for method, trial in group.items():
                result[(suite, method)].append(trial)
    if index:
        raise ValueError(index.keys())
    return result


def holm(tests: dict[tuple[Key, str], float]) -> dict[tuple[Key, str], float]:
    """Control familywise error over timing and deadline comparisons together."""
    adjusted = {}
    previous = 0.0
    for i, key in enumerate(sorted(tests, key=tests.__getitem__)):
        previous = min(1.0, max(previous, (len(tests) - i) * tests[key]))
        adjusted[key] = previous
    return adjusted


def main() -> None:
    """Write median paired ratios, simultaneous bounds and adjusted p-values."""
    pairs: dict[Key, tuple[list[Trial], list[Trial]]] = {}
    for name, suites in DESIGN.items():
        groups = read(name)
        for suite, methods in suites.items():
            for a, b in combinations(methods, 2):
                pairs[(name, suite, a, b)] = groups[(suite, a)], groups[(suite, b)]
    tests: dict[tuple[Key, str], float] = {}
    rows = {}
    for key, (first, second) in pairs.items():
        trials = list(zip(first, second, strict=True))
        ratios = [a.ms / b.ms for a, b in trials]
        wins = sum(r > 1 for r in ratios)
        losses = sum(r < 1 for r in ratios)
        tests[(key, "time")] = sign_test(wins, losses)
        if key[0] == "elimination":
            tests[(key, "finish")] = sign_test(
                sum(bool(a.masks) and not b.masks for a, b in trials),
                sum(bool(b.masks) and not a.masks for a, b in trials),
            )
        rows[key] = (
            median(t.ms for t in first),
            median(t.ms for t in second),
            median(ratios),
            *interval(ratios, len(pairs)),
            wins,
            losses,
            sum(bool(t.masks) for t in first),
            sum(bool(t.masks) for t in second),
        )
    adjusted = holm(tests)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "experiment",
            "suite",
            "A",
            "B",
            "A_ms",
            "B_ms",
            "A_over_B",
            "low",
            "high",
            "B_wins",
            "A_wins",
            "A_finished",
            "B_finished",
            "time_p_holm",
            "finish_p_holm",
        ]
    )
    for key, row in rows.items():
        values = (*row, adjusted[(key, "time")], adjusted.get((key, "finish")))
        out.writerow(
            [*key, *(f"{v:.7g}" if isinstance(v, float) else v for v in values)]
        )


if __name__ == "__main__":
    main()
