"""Compare strategies on identical input and check their inferred answers.

python3 benchmark.py 20 --native /tmp/closest_rank
python3 benchmark.py 100 --levels 5 --native /tmp/closest_rank
"""

from __future__ import annotations

import argparse
import subprocess
from functools import partial
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

import heuristic
import incremental
import local_sort
from similarity import (
    compare,
    differences,
    questions,
    random_ranks,
    verify_successors,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from similarity import (
        Ask,
        Difference,
    )

# Omit slow implementations above these numbers of Entities.
MAX_CLOSURE_SORT = 50
MAX_REFERENCE = 30
MAX_INCREMENTAL = 50


def timed[Result](run: Callable[[], Result]) -> tuple[Result, float]:
    """Return a function's result and the seconds it took."""
    start = perf_counter()
    result = run()
    return result, perf_counter() - start


def verify_rows(rows: list[list[int]], truth: dict[Difference, int]) -> None:
    """Check each Entity's local ranks against the true ranks."""
    for a, row in enumerate(rows):
        others = [b for b in range(len(rows)) if b != a]
        values = [truth[(min(a, b), max(a, b))] for b in others]
        local_rank = {value: i for i, value in enumerate(sorted(set(values)))}
        if [row[b] for b in others] != [local_rank[value] for value in values]:
            raise ValueError(f"Wrong local ranks for {a}")


def benchmark_row_sorts(n: int, ask: Ask, truth: dict[Difference, int]) -> None:
    """Measure the row sort with each way of reusing answers."""
    modes: list[local_sort.Reuse] = ["none", "bridge"]
    if n <= MAX_CLOSURE_SORT:
        modes.append("closure")
    for mode in modes:
        run = partial(local_sort.infer, n, ask, reuse=mode)
        (count, rows), elapsed = timed(run)
        verify_rows(rows, truth)
        print(f"row sort ({mode}): {count}, {elapsed:.6f} s")


def benchmark_closest_rank(n: int, ask: Ask, ranks: list[int]) -> set[int]:
    """Measure the Python Closest Rank strategies and return their question counts."""
    runs: list[tuple[str, Callable[[], tuple[int, list[int]]]]] = []
    if n <= MAX_REFERENCE:
        runs.append(("reference", lambda: heuristic.Strategy(n).run(ask)))
    if n <= MAX_INCREMENTAL:
        runs.append(("incremental", lambda: incremental.Strategy(n).run(ask)))
    counts: set[int] = set()
    for name, run in runs:
        (count, successors), elapsed = timed(run)
        verify_successors(successors, ranks, questions(n))
        print(f"{name}: {count}, {elapsed:.6f} s")
        counts.add(count)
    return counts


def benchmark_native(n: int, executable: str, ranks: list[int]) -> int:
    """Report the C++ program's own measurement and return its question count."""
    run = subprocess.run(
        [executable, str(n)],
        input=" ".join(map(str, ranks)),
        check=True,
        capture_output=True,
        text=True,
    )
    count = int(run.stdout.split()[1])
    print(f"native: {count}, {run.stderr.split()[1]} s")
    return count


def benchmark(n: int, seed: int, levels: int | None, native: str | None) -> None:
    """Measure inference with an inexpensive oracle. Check answers after timing."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible benchmark
    all_differences = differences(n)
    ranks = random_ranks(rng, len(all_differences), levels)
    truth = dict(zip(all_differences, ranks, strict=True))

    def ask(first: Difference, second: Difference) -> int:
        """Answer from the true ranks."""
        return compare(truth[first], truth[second])

    print(
        f"{n} Entities, {len(all_differences) * (n - 2)} questions, "
        f"seed {seed}, levels {levels or 'strict'}"
    )
    benchmark_row_sorts(n, ask, truth)
    counts = benchmark_closest_rank(n, ask, ranks)
    if native:
        counts.add(benchmark_native(n, native, ranks))
    if len(counts) > 1:
        raise ValueError(f"Closest Rank counts differ: {sorted(counts)}")


def main() -> None:
    """Run the benchmark described by the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--levels", type=int)
    parser.add_argument("--native", help="path to compiled closest_rank")
    args = parser.parse_args()
    benchmark(args.n, args.seed, args.levels, args.native)


if __name__ == "__main__":
    main()
