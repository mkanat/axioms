"""Measure how many other Similarity questions each Closest Rank answer settles."""

from __future__ import annotations

import argparse
from random import Random
from statistics import mean, median
from typing import TYPE_CHECKING

from incremental import Strategy
from similarity import (
    Closure,
    compare,
    incident_differences,
    questions,
    random_ranks,
    set_bits,
    verify_successors,
)

if TYPE_CHECKING:
    from similarity import (
        Difference,
    )


def gains(n: int, rng: Random, levels: int | None) -> list[int]:
    """Count new incident comparisons once each, excluding the question asked."""
    strategy = Strategy(n)
    indices = {d: i for i, d in enumerate(strategy.differences)}
    ranks = random_ranks(rng, len(indices), levels)
    incident = [sum(1 << i for i in row) for row in incident_differences(n)]
    masks = [incident[a] | incident[b] for a, b in strategy.differences]
    closure = Closure(len(indices))
    counts = [1] * len(masks)
    result: list[int] = []

    def ask(first: Difference, second: Difference) -> int:
        i, j = indices[first], indices[second]
        answer = compare(ranks[i], ranks[j])
        changed = closure.record(i, j, answer)
        gain = 0
        for k in set_bits(changed):
            count = (
                (closure.successors[k] | closure.predecessors[k]) & masks[k]
            ).bit_count()
            gain += count - counts[k]
            counts[k] = count
        if gain % 2 or gain < 2:
            raise ValueError("Bad count")
        result.append(gain // 2 - 1)
        return answer

    _, successors = strategy.run(ask)
    if successors != closure.successors:
        raise ValueError("Closures disagree")
    required = questions(n)
    verify_successors(closure.successors, ranks, required)
    if sum(result) + len(result) != len(required):
        raise ValueError("Missing answers")
    return result


def main() -> None:
    """Report means by fifth of the questions asked in each run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("--runs", type=int, default=100)
    args = parser.parse_args()
    if args.n < 4 or args.runs < 1:
        parser.error("Use at least four Entities and one run")
    for levels in (None, 5):
        rng = Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible samples
        runs = [gains(args.n, rng, levels) for _ in range(args.runs)]
        print(args.n, levels, mean(map(len, runs)), median(map(max, runs)))
        profiles = [
            [mean(r[k * len(r) // 5 : (k + 1) * len(r) // 5]) for k in range(5)]
            for r in runs
        ]
        for k, column in enumerate(zip(*profiles, strict=True)):
            peaks = sum(row[k] == max(row) for row in profiles)
            print(k + 1, mean(column), peaks)


if __name__ == "__main__":
    main()
