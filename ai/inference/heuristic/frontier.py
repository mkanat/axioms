"""Find and verify the optimal question budget at each round limit for n=3,4."""

from __future__ import annotations

from functools import cache
from itertools import combinations, permutations, product
from typing import TYPE_CHECKING

from similarity import Closure, compare, differences, questions, verify_successors

if TYPE_CHECKING:
    from collections.abc import Callable

type Batch = tuple[int, ...]
type Planner = Callable[[int, int, int], Batch | None]


def strict_sheets(n: int) -> list[int]:
    """Project every strict ordering onto the questions that can be asked."""
    pairs = questions(n)
    return sorted(
        {
            sum((order[i] < order[j]) << k for k, (i, j) in enumerate(pairs))
            for order in permutations(range(len(differences(n))))
        }
    )


def masks(n: int, sheets: list[int]) -> list[int]:
    """For each question, mark all strict sheets favoring its first difference."""
    return [
        sum(((sheet >> k) & 1) << i for i, sheet in enumerate(sheets))
        for k in range(len(questions(n)))
    ]


def planner(n: int, sheets: list[int]) -> Planner:
    """Represent a state by one bit per surviving strict answer sheet."""
    yes = masks(n, sheets)

    def children(state: int, batch: Batch) -> list[int]:
        """Partition surviving sheets by their joint answers to the batch."""
        groups = [state]
        for i in batch:
            groups = [s for g in groups for s in (g & yes[i], g & ~yes[i]) if s]
        groups.sort(key=int.bit_count, reverse=True)
        return groups

    @cache
    def plan(state: int, rounds: int, budget: int) -> Batch | None:
        """Return a feasible first batch, or None if no strategy can succeed."""
        if state.bit_count() > (1 << budget):
            return None
        pending = tuple(i for i, mask in enumerate(yes) if 0 < (mask & state) < state)
        if len(pending) <= budget:
            return pending
        if rounds == 1:
            return None
        # Once budget - rounds + 1 questions have been asked, every
        # remaining budgeted question can have a round of its own.
        max_size = min(budget - 1, max(1, budget - rounds + 1))
        for size in range(1, max_size + 1):
            for batch in combinations(pending, size):
                if all(
                    plan(child, rounds - 1, budget - size) is not None
                    for child in children(state, batch)
                ):
                    return batch
        return None

    return plan


def verify(n: int, sheets: list[int], plan: Planner, rounds: int, budget: int) -> int:
    """Replay the policy against all weak orders, preserving actual ties."""
    pairs = questions(n)
    yes = masks(n, sheets)
    size = len(differences(n))
    seen: set[tuple[int, ...]] = set()
    for ranks in product(range(size), repeat=size):
        answers = tuple(compare(ranks[i], ranks[j]) for i, j in pairs)
        if answers in seen:
            continue
        seen.add(answers)
        state = (1 << len(sheets)) - 1
        left = budget
        actual = Closure(size)
        for r in range(rounds, 0, -1):
            batch = plan(state, r, left)
            if batch is None or len(batch) > left:
                raise ValueError("Missing or over-budget batch")
            left -= len(batch)
            for k in batch:
                actual.record(*pairs[k], answers[k])
                # On a tie, favor the lower difference index in the simulation.
                state &= yes[k] if answers[k] <= 0 else ~yes[k]
            if state.bit_count() == 1:
                break
        verify_successors(actual.successors, ranks, pairs)
    return len(seen)


def main() -> None:
    """Report optimal guarantees until the unrestricted optimum is reached."""
    print("n  strict  all  rounds  questions  first batch indices")
    for n in (3, 4):
        sheets = strict_sheets(n)
        plan = planner(n, sheets)
        start = (1 << len(sheets)) - 1
        lower = (len(sheets) - 1).bit_length()
        high = len(questions(n))
        optimum = next(
            b for b in range(lower, high + 1) if plan(start, b, b) is not None
        )
        for rounds in range(1, optimum + 1):
            for budget in range(optimum, high + 1):
                first = plan(start, rounds, budget)
                if first is not None:
                    count = verify(n, sheets, plan, rounds, budget)
                    print(n, len(sheets), count, rounds, budget, first, flush=True)
                    high = budget
                    break
            if high == optimum:
                break


if __name__ == "__main__":
    main()
