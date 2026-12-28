"""Batch Closest Rank questions whose answers can vary independently."""

from __future__ import annotations

import argparse
from itertools import pairwise
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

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


def candidates(knowledge: Closure, rows: list[list[int]]) -> list[tuple[int, int, int]]:
    """Offer neighboring representatives in increasing score gap order."""
    scores = [knowledge.score(i) for i in range(len(knowledge.successors))]
    equal = [
        x & y for x, y in zip(knowledge.successors, knowledge.predecessors, strict=True)
    ]
    choices: list[tuple[int, int, int]] = []
    for row in rows:
        seen = 0
        unique: list[int] = []
        for i in row:
            if not (seen >> i & 1):
                seen |= equal[i]
                unique.append(i)
        unique.sort(key=scores.__getitem__)
        for i, j in pairwise(unique):
            if knowledge.answer(i, j) is None:
                choices.append((scores[j] - scores[i], min(i, j), max(i, j)))
    return sorted(choices)


def choose(knowledge: Closure, rows: list[list[int]], limit: int) -> list[Question]:
    """Temporarily tie each accepted pair to rule out overlapping inferences."""
    trial = knowledge.copy()
    batch: list[Question] = []
    for _, i, j in candidates(knowledge, rows):
        if trial.answer(i, j) is None:
            batch.append((i, j))
            if len(batch) == limit:
                break
            trial.record(i, j, 0)
    return batch


def infer(
    n: int, limit: int, ask: Callable[[list[Question]], list[int]]
) -> tuple[int, int, list[int]]:
    """Send whole batches to ask. Questions use difference indices."""
    if limit < 1:
        raise ValueError("Batch size must be positive")
    rows = incident_differences(n)
    knowledge = Closure(n * (n - 1) // 2)
    count = rounds = 0
    while batch := choose(knowledge, rows, limit):
        answers = ask(batch)
        for (i, j), answer in zip(batch, answers, strict=True):
            if knowledge.answer(i, j) is not None:
                raise ValueError("Redundant comparison")
            knowledge.record(i, j, check_answer(answer))
        rounds += 1
        count += len(batch)
    return count, rounds, knowledge.successors


def benchmark(n: int, samples: int, levels: int | None, limits: list[int]) -> None:
    """Use the same inputs at each batch size and verify the final answers."""
    pairs = differences(n)
    required = questions(n)
    rng = Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible benchmark
    inputs = [random_ranks(rng, len(pairs), levels) for _ in range(samples)]
    for limit in limits:
        counts = rounds = 0
        elapsed = 0.0
        for ranks in inputs:
            start = perf_counter()
            if limit == 1:
                truth = dict(zip(pairs, ranks, strict=True))
                count, final = incremental.Strategy(n).run(
                    lambda a, b, t=truth: compare(t[a], t[b])
                )
                steps = count
            else:
                count, steps, final = infer(
                    n,
                    limit,
                    lambda batch, r=ranks: [compare(r[i], r[j]) for i, j in batch],
                )
            elapsed += perf_counter() - start
            verify_successors(final, ranks, required)
            counts += count
            rounds += steps
        print(
            n,
            levels or "strict",
            limit,
            counts / samples,
            rounds / samples,
            round(elapsed / samples, 4),
            flush=True,
        )


def main() -> None:
    """Print size, model, batch limit, mean questions, rounds and seconds."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("--samples", type=int, default=1)
    parser.add_argument("--limits", type=int, nargs="+", default=[1, 16, 64, 256, 1024])
    parser.add_argument("--levels", type=int)
    args = parser.parse_args()
    if args.samples < 1 or (args.levels is not None and args.levels < 1):
        parser.error("samples and levels must be positive")
    benchmark(args.n, args.samples, args.levels, args.limits)


if __name__ == "__main__":
    main()
