"""Closest Rank Heuristic for n individual Entities, with ties.

Run with a size to enumerate every valid answer set, e.g. python3 heuristic.py 4.
For larger sizes use --samples N to draw random orderings of the differences.
"""

from __future__ import annotations

import argparse
from collections import Counter
from random import Random
from typing import TYPE_CHECKING

from similarity import (
    Closure,
    check_answer,
    compare,
    differences,
    questions,
    random_ranks,
    verify_successors,
)

if TYPE_CHECKING:
    from similarity import (
        Ask,
        Difference,
        Question,
    )

MAX_EXHAUSTIVE_ENTITIES = 5


def closest_question(
    closure: Closure, pending: list[Question]
) -> tuple[Question | None, list[Question]]:
    """Return the first question with the smallest score gap, and all unanswered ones."""
    scores = [closure.score(i) for i in range(len(closure.successors))]
    known = [
        larger | smaller
        for larger, smaller in zip(
            closure.successors, closure.predecessors, strict=True
        )
    ]
    unanswered = [(i, j) for i, j in pending if not known[i] >> j & 1]
    closest = min(
        unanswered,
        key=lambda pair: abs(scores[pair[0]] - scores[pair[1]]),
        default=None,
    )
    return closest, unanswered


class Strategy:
    """Choose questions by scanning every unanswered one."""

    def __init__(self, n: int) -> None:
        """List the differences and questions for n Entities."""
        self.differences: list[Difference] = differences(n)
        self.questions: list[Question] = questions(n)

    def run(self, ask: Ask) -> tuple[int, list[int]]:
        """Return the number of questions asked and the final Closure.successors."""
        closure = Closure(len(self.differences))
        question, pending = closest_question(closure, self.questions)
        count = 0
        while question is not None:
            i, j = question
            answer = check_answer(ask(self.differences[i], self.differences[j]))
            closure.record(i, j, answer)
            count += 1
            question, pending = closest_question(closure, pending)
        return count, closure.successors

    def exhaustive(self) -> Counter[int]:
        """Tally the questions asked over every distinct valid answer set."""
        counts: Counter[int] = Counter()

        def visit(closure: Closure, pending: list[Question], depth: int) -> None:
            """Branch on each possible answer to the next question."""
            question, pending = closest_question(closure, pending)
            if question is None:
                counts[depth] += 1
                return
            for answer in (-1, 0, 1):
                branch = closure.copy()
                branch.record(*question, answer)
                visit(branch, pending, depth + 1)

        visit(Closure(len(self.differences)), self.questions, 0)
        return counts

    def sample(self, trials: int, seed: int, levels: int | None) -> Counter[int]:
        """Tally the questions asked over random ranks, checking every answer."""
        rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible samples
        return Counter(
            self._run_on_ranks(random_ranks(rng, len(self.differences), levels))
            for _ in range(trials)
        )

    def _run_on_ranks(self, ranks: list[int]) -> int:
        """Return the number of questions asked when these ranks are the truth."""
        truth = dict(zip(self.differences, ranks, strict=True))
        count, successors = self.run(lambda a, b: compare(truth[a], truth[b]))
        verify_successors(successors, ranks, self.questions)
        return count


def main() -> None:
    """Print a summary and the full distribution of the number of questions asked."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="?", default=4)
    parser.add_argument("--samples", type=int)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--levels", type=int, help="sample with this many rank labels")
    args = parser.parse_args()
    if args.samples is None and (
        args.n > MAX_EXHAUSTIVE_ENTITIES or args.levels is not None
    ):
        parser.error("provide --samples for n > 5 or when using --levels")
    if any(x is not None and x < 1 for x in (args.samples, args.levels)):
        parser.error("samples and levels must be positive")

    strategy = Strategy(args.n)
    if args.samples is None:
        counts = strategy.exhaustive()
    else:
        counts = strategy.sample(args.samples, args.seed, args.levels)
    runs = counts.total()
    mean = sum(asked * times for asked, times in counts.items()) / runs
    print(args.n, len(strategy.questions), runs, mean, min(counts), max(counts))
    print(sorted(counts.items()))


if __name__ == "__main__":
    main()
