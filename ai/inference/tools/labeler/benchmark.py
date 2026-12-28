"""Compare required judgments on the same rankings and known facts."""

from __future__ import annotations

from functools import cmp_to_key, partial
from itertools import combinations
from random import Random
from statistics import mean
from time import perf_counter
from typing import TYPE_CHECKING

from ai.inference.tools.labeler.assistant import VALUES, Assistant

if TYPE_CHECKING:
    from ai.inference.tools.labeler.assistant import Question


def trial(
    items: list[str],
    truth: dict[tuple[str, str], int],
    known: list[Question],
    strategy: str,
    anchor: str | None,
) -> int:
    """Require every approach to reproduce every rank, including ties."""
    count = 0
    session = Assistant(items, anchor=anchor)

    def rank(a: str, x: str) -> int:
        return truth[(min(a, x), max(a, x))]

    def judge(a: str, x: str, y: str) -> None:
        left, right = rank(a, x), rank(a, y)
        answer = "equal" if left == right else "left" if left < right else "right"
        session.add(a, x, y, answer)

    def consult(a: str, x: str, y: str) -> int:
        nonlocal count
        value = session.infer(a, x, y)
        if value is None:
            count += 1
            judge(a, x, y)
            value = session.infer(a, x, y)
        if value is None:
            raise RuntimeError("Missing answer")
        return VALUES[value]

    for question in known:
        judge(*question)
    if strategy == "assistant":
        while (question := session.next_question()) is not None:
            if session.infer(*question) is not None:
                raise RuntimeError("Redundant question")
            consult(*question)
    else:
        for a in [anchor] if anchor is not None else items:
            candidates = [x for x in items if x != a]
            sorted(candidates, key=cmp_to_key(partial(consult, a)))
    for a, groups in session.rankings().items():
        for i, group in enumerate(groups):
            if any(rank(a, x) != rank(a, group[0]) for x in group):
                raise RuntimeError("Incorrect tie")
            if i and rank(a, groups[i - 1][0]) >= rank(a, group[0]):
                raise RuntimeError("Incorrect ordering")
    return count


def compare(
    n: int, levels: int | None, prior: int, trials: int, *, all_anchors: bool
) -> None:
    """Compare equally seeded runs with identical labels under both policies."""
    items = [str(x) for x in range(n)]
    anchor = None if all_anchors else "*"
    questions = [
        (a, x, y)
        for a in (items if anchor is None else [anchor])
        for x, y in combinations(items, 2)
        if a not in {x, y}
    ]
    edges = (
        list(combinations(sorted(items), 2))
        if anchor is None
        else [("*", x) for x in items]
    )
    rng = Random(20261227)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible samples
    cases = []
    for _ in range(trials):
        ranks = (
            [rng.randrange(levels) for _ in edges]
            if levels
            else rng.sample(range(len(edges)), len(edges))
        )
        cases.append(
            (dict(zip(edges, ranks, strict=True)), rng.sample(questions, prior))
        )
    print(n, all_anchors, levels, prior, trials, end=" ")
    measurements: dict[str, list[int]] = {}
    for strategy in ("sorted", "assistant"):
        start = perf_counter()
        counts = [
            trial(items, truth, known, strategy, anchor) for truth, known in cases
        ]
        measurements[strategy] = counts
        elapsed = (perf_counter() - start) * 1000 / trials
        print(f"{strategy} {mean(counts):.2f} {elapsed:.3f}ms", end=" ")
    saved = [
        a - b
        for a, b in zip(measurements["sorted"], measurements["assistant"], strict=True)
    ]
    print(
        "wins",
        sum(delta > 0 for delta in saved),
        "losses",
        sum(delta < 0 for delta in saved),
    )


def main() -> None:
    """Run the benchmark suite."""
    for levels in (None, 5):
        for n, prior, trials in [
            (10, 0, 1000),
            (10, 12, 1000),
            (32, 0, 500),
            (32, 64, 500),
        ]:
            compare(n, levels, prior, trials, all_anchors=False)
        compare(12, levels, 0, 200, all_anchors=True)


if __name__ == "__main__":
    main()
