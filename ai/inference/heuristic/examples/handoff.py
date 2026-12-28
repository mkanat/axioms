"""Test a handoff from Closest Rank matching to score-guided partitioning."""

from __future__ import annotations

from random import Random
from statistics import mean

import adaptive_batch
import batch_closest
from similarity import (
    Closure,
    compare,
    incident_differences,
    questions,
    random_ranks,
    verify_successors,
)


def solve(n: int, ranks: list[int], policy: str, seed: int) -> tuple[int, int]:
    """Only the simulated answers and final verification can see ranks."""
    rows = incident_differences(n)
    known = Closure(len(ranks))
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible pivot tie breaking
    groups: list[list[int]] = rows.copy()
    count = rounds = 0
    while policy in {"matching", "uncapped"} or (
        policy in {"probe", "switch"} and not rounds
    ):
        batch = (
            batch_closest.choose(known, rows, len(ranks))
            if policy == "uncapped"
            else adaptive_batch.choose(known, rows)
        )
        if not batch:
            groups = []
            break
        ties = 0
        for i, j in batch:
            answer = compare(ranks[i], ranks[j])
            known.record(i, j, answer)
            ties += answer == 0
        count += len(batch)
        rounds += 1
        if policy == "switch" and 10 * ties < len(batch):
            policy = "matching"

    while groups:
        pivots: list[int] = []
        batch = []
        for group in groups:
            rng.shuffle(group)
            group.sort(key=known.score)
            pivot = group[len(group) // 2]
            pivots.append(pivot)
            batch.extend((i, pivot) for i in group if known.answer(i, pivot) is None)
        classes = [
            (a & b & -(a & b)).bit_length() - 1
            for a, b in zip(known.successors, known.predecessors, strict=True)
        ]
        unique = {
            (min(classes[i], classes[j]), max(classes[i], classes[j])): (i, j)
            for i, j in batch
        }
        batch = list(unique.values())
        for i, j in batch:
            known.record(i, j, compare(ranks[i], ranks[j]))
        count += len(batch)
        rounds += bool(batch)
        groups = [
            part
            for group, pivot in zip(groups, pivots, strict=True)
            for sign in (-1, 1)
            if len(part := [i for i in group if known.answer(i, pivot) == sign]) > 1
        ]
    verify_successors(known.successors, ranks, questions(n))
    return count, rounds


def main() -> None:
    """Compare the strategies on identical inputs."""
    n = 30
    for levels in (None, 20, 5, 2):
        inputs = []
        for seed in range(40):
            rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible inputs
            inputs.append(random_ranks(rng, n * (n - 1) // 2, levels))
        for policy in ("matching", "uncapped", "pivot", "probe", "switch"):
            runs = [solve(n, ranks, policy, 1000 + i) for i, ranks in enumerate(inputs)]
            print(
                levels,
                policy,
                mean(q for q, _ in runs),
                mean(r for _, r in runs),
                flush=True,
            )


if __name__ == "__main__":
    main()
