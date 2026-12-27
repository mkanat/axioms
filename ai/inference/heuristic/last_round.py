"""Test a sufficient condition for finishing a Similarity search in one batch."""

from __future__ import annotations

import argparse
from itertools import combinations
from random import Random
from typing import TYPE_CHECKING

import adaptive_batch
from batch_closest import choose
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


def open_pairs(
    knowledge: Closure, rows: list[list[int]], limit: float
) -> list[Question] | None:
    """List one question per open class pair, stopping if there are too many."""
    representatives = []
    for larger, smaller in zip(
        knowledge.successors, knowledge.predecessors, strict=True
    ):
        equal = larger & smaller
        representatives.append((equal & -equal).bit_length() - 1)

    result: dict[Question, Question] = {}
    for row in rows:
        # The first member of a class globally may not occur on this list.
        local = {representatives[i]: i for i in row}
        for a, b in combinations(local, 2):
            if knowledge.answer(a, b) is None:
                key = (min(a, b), max(a, b))
                result[key] = local[a], local[b]
                if len(result) > limit:
                    return None
    return list(result.values())


def must_continue(
    knowledge: Closure, rows: list[list[int]], batch: list[Question]
) -> bool:
    """If even hypothetical ties leave something open, the batch can never finish."""
    trial = knowledge.copy()
    for i, j in batch:
        trial.record(i, j, 0)
    return any(
        trial.answer(i, j) is None for row in rows for i, j in combinations(row, 2)
    )


def final_batch(
    knowledge: Closure,
    rows: list[list[int]],
    batch: list[Question],
    price: float,
    *,
    safe: bool = True,
) -> list[Question] | None:
    """Return a replacement final batch, or None to keep the proposed batch.

    The proposed batch must pass the independence test. The default guarantees
    no increase in questions plus price times rounds on any input. Set safe=False
    to optimize the worst remaining cost whenever the minimax test succeeds.
    """
    if price < 0:
        raise ValueError("Round price must be nonnegative")
    final = open_pairs(knowledge, rows, len(batch) + price + int(safe))
    if final is None or (safe and not must_continue(knowledge, rows, batch)):
        return None
    return final


def trial(
    n: int, ranks: list[int], prices: list[int], *, matching: bool, safe: bool
) -> list[tuple[int, int]]:
    """Share the original strategy's prefix among all prices, checking every finish."""
    rows = incident_differences(n)
    required = questions(n)
    known = Closure(len(ranks))
    count = rounds = 0
    pending = set(prices)
    results: dict[int, tuple[int, int]] = {}
    while batch := (
        adaptive_batch.choose(known, rows)
        if matching
        else choose(known, rows, len(ranks))
    ):
        if pending:
            final = final_batch(known, rows, batch, max(pending), safe=safe)
            if final is not None:
                check = known.copy()
                for i, j in final:
                    check.record(i, j, compare(ranks[i], ranks[j]))
                verify_successors(check.successors, ranks, required)
                for price in pending.copy():
                    if len(final) <= len(batch) + price + int(safe):
                        results[price] = count + len(final), rounds + 1
                        pending.remove(price)
        for i, j in batch:
            known.record(i, j, compare(ranks[i], ranks[j]))
        count += len(batch)
        rounds += 1
    verify_successors(known.successors, ranks, required)
    return [(count, rounds), *(results.get(price, (count, rounds)) for price in prices)]


def main() -> None:
    """Compare the unlimited batch baseline with several round prices."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="?", default=30)
    parser.add_argument("--minimax", action="store_true")
    parser.add_argument("--matching", action="store_true")
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--prices", type=int, nargs="+", default=[0, 1, 10, 100, 1000])
    args = parser.parse_args()
    if args.samples < 1 or args.n < 2 or min(args.prices) < 0:
        parser.error(
            "Require two or more Entities, positive samples and nonnegative prices"
        )
    print("ranks price mean_questions mean_rounds mean_savings wins ties losses")
    for levels in (None, 5):
        rng = Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible samples
        size = args.n * (args.n - 1) // 2
        runs = [
            trial(
                args.n,
                random_ranks(rng, size, levels),
                args.prices,
                safe=not args.minimax,
                matching=args.matching,
            )
            for _ in range(args.samples)
        ]
        for index, price in enumerate([0, *args.prices]):
            q = r = savings = wins = losses = 0
            for run in runs:
                a, b = run[0]
                c, d = run[index]
                gain = a - c + price * (b - d)
                if not args.minimax and gain < 0:
                    raise ValueError("Safe finish increased cost")
                wins += gain > 0
                losses += gain < 0
                q += c
                r += d
                savings += gain
            print(
                levels or "distinct",
                price if index else "base",
                q / args.samples,
                r / args.samples,
                savings / args.samples,
                wins,
                args.samples - wins - losses,
                losses,
            )


if __name__ == "__main__":
    main()
