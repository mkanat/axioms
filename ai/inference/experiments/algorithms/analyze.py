"""Summarize paired tests and familywise median intervals."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median

METHODS = {
    "one": ("Search", "Closure"),
    "batch": ("Search", "Closure"),
    "held": ("Search", "Closure"),
    "implied": ("Search", "Closure"),
    "pairs": ("Matching", "Ideals", "Linear"),
    "nested": ("Matching", "Ideals", "Linear"),
    "mixed": ("Euclidean", "Hybrid"),
    "partial": ("Euclidean", "Hybrid"),
}
EXTRA = {"full": ("Matching", "Ideals"), "sparse": ("Matching", "Ideals")}
DEADLINE = 250


@dataclass(frozen=True)
class Timing:
    """One method run with setup and query costs in milliseconds."""

    seed: int
    setup: float
    queries: float
    missed: bool
    counts: tuple[int, int, int]

    @property
    def total(self) -> float:
        """Charge a missed deadline its full budget, excluding solver overshoot."""
        return DEADLINE if self.missed else self.setup + self.queries


type Table = dict[tuple[str, str], dict[int, Timing]]


def read(path: Path, *, extra: bool = False) -> Table:
    """Require matched blocks, matching seeds, and complete outcome accounting."""
    table: Table = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            key = (row["workload"], row["method"])
            group = table[key]
            i = int(row["block"])
            counts = (int(row["forced"]), int(row["partial"]), int(row["open"]))
            missed = bool(int(row["timeout"]))
            if i in group or sum(counts) + int(missed) != int(row["queries"]):
                raise ValueError(row)
            group[i] = Timing(
                int(row["seed"]),
                int(row["setup_ns"]) / 1e6,
                int(row["query_ns"]) / 1e6,
                missed,
                counts,
            )
    suites = EXTRA if extra else METHODS
    n = len(next(iter(table.values())))
    if n < 2:
        raise ValueError("Need at least two completed blocks")
    for suite, methods in suites.items():
        for i in range(n):
            values = [table[(suite, m)][i] for m in methods]
            if (
                len({t.seed for t in values}) != 1
                or len({t.counts for t in values if not t.missed}) > 1
            ):
                raise ValueError((suite, i))
    if sum(map(len, table.values())) != n * sum(map(len, suites.values())):
        raise ValueError("Unexpected or incomplete trials")
    return table


def sign_test(a: int, b: int) -> float:
    """Exact two-sided binomial sign test after removing paired ties."""
    n = a + b
    return min(1.0, 2 * sum(comb(n, j) for j in range(min(a, b) + 1)) / 2**n)


def interval(ratios: list[float], comparisons: int) -> tuple[float, float]:
    """Invert binomial tails for a distribution-free median interval."""
    n = len(ratios)
    k = 0
    while k < n // 2 and sign_test(k, n - k) <= 0.05 / comparisons:
        k += 1
    ordered = sorted(ratios)
    return (ordered[k - 1], ordered[-k]) if k else (0.0, float("inf"))


def summarize(table: Table) -> None:
    """Test paired times and completion rates, applying Holm across both."""
    suites = METHODS | EXTRA
    comparisons = sum(comb(len(m), 2) for m in suites.values())
    tests: list[tuple[float, str]] = []
    for name, methods in suites.items():
        for method in methods:
            runs = list(table[(name, method)].values())
            counts = tuple(map(sum, zip(*(t.counts for t in runs), strict=True)))
            print(
                name,
                method,
                f"setup {median(t.setup for t in runs):.4f} query {median(t.queries for t in runs):.4f} total {median(t.total for t in runs):.4f} ms",
                counts,
                "missed",
                sum(t.missed for t in runs),
            )
        for a, b in combinations(methods, 2):
            pairs = [(x, table[(name, b)][i]) for i, x in table[(name, a)].items()]
            ratios = [x.total / y.total for x, y in pairs]
            wins = sum(v > 1 for v in ratios)
            losses = sum(v < 1 for v in ratios)
            low, high = interval(ratios, comparisons)
            tests.append(
                (
                    sign_test(wins, losses),
                    f"{name} {a}/{b} {median(ratios):.4g} [{low:.4g}, {high:.4g}] (+{wins}, -{losses})",
                )
            )
            if name in {"mixed", "partial"}:
                gain = sum(x.missed and not y.missed for x, y in pairs)
                loss = sum(y.missed and not x.missed for x, y in pairs)
                tests.append(
                    (sign_test(gain, loss), f"{name} completion (+{gain}, -{loss})")
                )
    corrected = 0.0
    for i, (p, label) in enumerate(sorted(tests)):
        corrected = max(corrected, min(1.0, (len(tests) - i) * p))
        print(f"Holm p={corrected:.4g}", label)


if __name__ == "__main__":
    summarize(read(Path(sys.argv[1])) | read(Path(sys.argv[2]), extra=True))
