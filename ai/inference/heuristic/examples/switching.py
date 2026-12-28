"""Benchmark a price-dependent switch between two Closest Rank policies."""

from __future__ import annotations

import argparse
from random import Random
from statistics import mean
from time import perf_counter
from typing import TYPE_CHECKING, NamedTuple

import adaptive_batch
import batch_closest
import last_round
from similarity import (
    Closure,
    compare,
    incident_differences,
    questions,
    random_ranks,
    verify_successors,
)

if TYPE_CHECKING:
    from similarity import Question


class Result(NamedTuple):
    """Cost and decisions on a verified instance."""

    cost: int
    count: int
    rounds: int
    matches: int
    full: int
    finished: bool
    elapsed: float


def choose(
    known: Closure, rows: list[list[int]], price: int, policy: str = "switch"
) -> tuple[list[Question], str, bool]:
    """Return the next batch, policy to pass back next round and early finish flag."""
    if price < 0 or policy not in {"matching", "uncapped", "switch"}:
        raise ValueError("Invalid price or policy")
    size = len(known.successors)
    batch: list[Question] = []
    if policy != "uncapped":
        batch = adaptive_batch.choose(known, rows)
        if policy == "switch" and len(batch) <= size / 8 + 4 * price:
            policy = "uncapped"
    if policy == "uncapped":
        batch = batch_closest.choose(known, rows, size)
    if batch:
        final = last_round.final_batch(known, rows, batch, price, safe=False)
        if final is not None and len(final) > len(batch):
            return final, policy, True
    return batch, policy, False


def measure(
    n: int, ranks: list[int], price: int, policy: str, required: list[Question]
) -> Result:
    """Simulate one run. Only the answer loop sees the input order."""
    start = perf_counter()
    rows = incident_differences(n)
    size = len(ranks)
    known = Closure(size)
    matches = full = count = 0
    while True:
        batch, policy, finished = choose(known, rows, price, policy)
        if not batch:
            break
        if not finished:
            if policy == "uncapped":
                full += 1
            else:
                matches += 1
        count += len(batch)
        for i, j in batch:
            known.record(i, j, compare(ranks[i], ranks[j]))
        if finished:
            break
    elapsed = perf_counter() - start
    verify_successors(known.successors, ranks, required)
    rounds = matches + full + int(finished)
    return Result(
        count + price * rounds, count, rounds, matches, full, finished, elapsed
    )


def benchmark(n: int, samples: int, seed: int, levels: int | None, price: int) -> None:
    """Rotate the run order while comparing all policies on identical inputs."""
    size = n * (n - 1) // 2
    required = questions(n)
    policies = ["matching", "uncapped", "switch"]
    results: dict[str, list[Result]] = {policy: [] for policy in policies}
    for offset in range(samples):
        rng = Random(seed + offset)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible experiments
        ranks = random_ranks(rng, size, levels)
        for policy in policies:
            results[policy].append(measure(n, ranks, price, policy, required))
        policies.append(policies.pop(0))
    print(n, levels or "distinct", price, flush=True)
    for policy, runs in results.items():
        print(
            policy,
            round(mean(x.cost for x in runs), 2),
            round(mean(x.count for x in runs), 2),
            round(mean(x.rounds for x in runs), 2),
            sum(x.matches > 0 and x.full > 0 for x in runs),
            sum(x.finished for x in runs),
            round(1000 * mean(x.elapsed for x in runs), 3),
            flush=True,
        )
    gains = [
        min(a.cost, b.cost) - c.cost for a, b, c in zip(*results.values(), strict=True)
    ]
    print(
        "wins/ties/losses",
        sum(x > 0 for x in gains),
        gains.count(0),
        sum(x < 0 for x in gains),
        flush=True,
    )


def main() -> None:
    """Test distinct differences and five levels at several round prices."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="?", default=30)
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--seed", type=int, default=2000)
    parser.add_argument("--prices", type=int, nargs="+", default=[0, 10, 25, 50])
    args = parser.parse_args()
    if args.n < 3 or args.samples < 1 or min(args.prices) < 0:
        parser.error(
            "Use at least three Entities, positive samples and nonnegative prices"
        )
    if args.examples:
        size = args.n * (args.n - 1) // 2
        for price in args.prices:
            for label, ranks in [("ordered", list(range(size))), ("ties", [0] * size)]:
                for policy in ["matching", "uncapped", "switch"]:
                    print(
                        label,
                        price,
                        policy,
                        measure(args.n, ranks, price, policy, questions(args.n)),
                    )
        return
    print("policy cost questions rounds mixed_runs early_finishes ms")
    for levels in (None, 5):
        for price in args.prices:
            benchmark(args.n, args.samples, args.seed, levels, price)


if __name__ == "__main__":
    main()
