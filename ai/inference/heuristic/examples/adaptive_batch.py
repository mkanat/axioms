"""Choose independent batches by giving each class of equal differences one turn."""

from __future__ import annotations

import argparse
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter
from typing import TYPE_CHECKING, NamedTuple

import batch_closest
import incremental
from similarity import (
    Closure,
    check_answer,
    compare,
    differences,
    incident_differences,
    questions,
    random_ranks,
    verify_successors,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from similarity import Question


def choose(knowledge: Closure, rows: list[list[int]]) -> list[Question]:
    """Match disjoint classes greedily, retaining the batch independence guarantee."""
    trial = knowledge.copy()
    used = 0
    batch: list[Question] = []
    for _, i, j in batch_closest.candidates(knowledge, rows):
        if (used >> i) & 1 or (used >> j) & 1 or trial.answer(i, j) is not None:
            continue
        batch.append((i, j))
        for x in (i, j):
            used |= knowledge.successors[x] & knowledge.predecessors[x]
        trial.record(i, j, 0)
    return batch


def infer(
    n: int, ask: Callable[[list[Question]], list[int]]
) -> tuple[int, int, list[int]]:
    """Compute the full closure of the chosen answers, sending one batch per round."""
    rows = incident_differences(n)
    knowledge = Closure(n * (n - 1) // 2)
    count = rounds = 0
    while batch := choose(knowledge, rows):
        answers = ask(batch)
        for (i, j), answer in zip(batch, answers, strict=True):
            if knowledge.answer(i, j) is not None:
                raise ValueError("Redundant comparison")
            knowledge.record(i, j, check_answer(answer))
        rounds += 1
        count += len(batch)
    return count, rounds, knowledge.successors


class Result(NamedTuple):
    """Cost of one verified run."""

    count: int
    rounds: int
    seconds: float


def measure(
    n: int, ranks: list[int], limit: int | None, required: list[Question]
) -> Result:
    """Use zero for an uncapped batch or None for the matching rule."""

    def ask(batch: list[Question]) -> list[int]:
        return [compare(ranks[i], ranks[j]) for i, j in batch]

    start = perf_counter()
    if limit == 1:
        truth = dict(zip(differences(n), ranks, strict=True))
        count, final = incremental.Strategy(n).run(
            lambda a, b: compare(truth[a], truth[b])
        )
        rounds = count
    elif limit is not None:
        count, rounds, final = batch_closest.infer(n, limit or len(ranks), ask)
    else:
        count, rounds, final = infer(n, ask)
    seconds = perf_counter() - start
    verify_successors(final, ranks, required)
    return Result(count, rounds, seconds)


def benchmark(
    n: int, samples: int, levels: int | None, seed: int, limits: list[int]
) -> None:
    """Cycle the timing order and count paired wins against each baseline."""
    required = questions(n)
    size = n * (n - 1) // 2
    choices: list[int | None] = [*limits, None]
    results: dict[int | None, list[Result]] = {choice: [] for choice in choices}
    for t in range(samples):
        rng = Random(seed + t)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible test input
        ranks = random_ranks(rng, size, levels)
        offset = t % len(choices)
        for choice in choices[offset:] + choices[:offset]:
            results[choice].append(measure(n, ranks, choice, required))
    print(n, levels or "strict", samples, "samples")
    print("policy    questions    rounds    seconds    matching wins on questions")
    for choice, runs in results.items():
        wins = sum(a.count < b.count for a, b in zip(results[None], runs, strict=True))
        name = "match" if choice is None else str(choice or "uncapped")
        print(
            f"{name:8} {mean(x.count for x in runs):10.2f} {mean(x.rounds for x in runs):9.2f} {mean(x.seconds for x in runs):10.5f}",
            wins if choice is not None else "-",
            flush=True,
        )


def check_examples(n: int) -> None:
    """Exhaust four Entities and test two structured orderings at the requested size."""
    required = questions(4)
    sheets = {
        tuple(compare(r[i], r[j]) for i, j in required): list(r)
        for r in product(range(6), repeat=6)
    }
    if len(sheets) != 3147:
        raise ValueError("Unexpected number of four-Entity answer sets")
    print("Four Entities. Limit, mean questions, maximum questions, maximum rounds")
    for limit in (1, 0, None):
        runs = [measure(4, r, limit, required) for r in sheets.values()]
        print(
            limit,
            mean(x.count for x in runs),
            max(x.count for x in runs),
            max(x.rounds for x in runs),
        )
    m = n * (n - 1) // 2
    print(n, "Entities. Limit, all ties (Q,R), alphabetic ranks (Q,R)")
    for limit in (1, 0, None):
        print(
            limit,
            *(
                measure(n, r, limit, questions(n))[:2]
                for r in ([0] * m, list(range(m)))
            ),
        )


def main() -> None:
    """Benchmark on distinct differences and five ranks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="?", default=30)
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument(
        "--limits", type=int, nargs="+", default=[1, 16, 64, 128, 256, 0]
    )
    args = parser.parse_args()
    if (
        args.samples < 1
        or min(args.limits) < 0
        or len(set(args.limits)) != len(args.limits)
    ):
        parser.error("Use positive samples and distinct nonnegative limits")
    if args.examples:
        check_examples(args.n)
        return
    for levels in (None, 5):
        benchmark(args.n, args.samples, levels, args.seed, args.limits)


if __name__ == "__main__":
    main()
