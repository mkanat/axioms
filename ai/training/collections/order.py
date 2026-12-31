"""Use observed positions to order a supplied set of words."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, permutations
from typing import TYPE_CHECKING

from ai.training.collections.align import leaders

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.collections.align import Intervals, Mobility, Pair, Row


def external(data: Mobility, pair: Pair, row: Row) -> tuple[int, ...]:
    """Count witnesses to each required signed position relative to L and R."""
    left, right = pair
    return tuple(
        count
        for i, word in enumerate(row, start=1)
        for count in (
            data.after[i][left][word],
            data.before[len(row) + 1 - i][right][word],
        )
    )


def rankings(
    data: Mobility, pair: Pair, control: Pair, words: Row
) -> dict[str, set[Row]]:
    """Treat every permutation equally and preserve every top tie."""
    scores: defaultdict[str, dict[Row, tuple[int, ...]]] = defaultdict(dict)
    for row in permutations(words):
        outside = external(data, pair, row)
        inside = tuple(
            data.after[j - i][row[i]][row[j]]
            for i, j in combinations(range(len(row)), 2)
        )
        scores["positions"][row] = (sum(c > 0 for c in outside),)
        scores["endpoints"][row] = tuple(sorted(outside))
        scores["rotated"][row] = tuple(sorted(external(data, control, row)))
        scores["interior"][row] = tuple(sorted(inside))
        scores["combined"][row] = tuple(sorted(outside + inside))
    return {method: leaders(options) for method, options in scores.items()}


def measure_order(
    data: Mobility, intervals: Intervals, probes: Iterable[tuple[Pair, Row]]
) -> None:
    """Discard unknown words, repeated interior words and any familiar ordering."""
    cases = [
        (pair, truth)
        for pair, truth in probes
        if len(set(truth)) == len(truth)
        and all(w in data.vocabulary for w in (*pair, *truth))
        and not any(row in intervals.all for row in permutations(truth))
    ]
    credit: defaultdict[str, float] = defaultdict(float)
    ties: Counter[str] = Counter()
    for i, (pair, truth) in enumerate(cases):
        control = cases[(i + len(cases) // 2) % len(cases)][0]
        for method, best in rankings(data, pair, control, tuple(sorted(truth))).items():
            credit[method] += (truth in best) / len(best)
            ties[method] += len(best) > 1
    print("order method N ties credit exact%")
    for method, total in credit.items():
        print(
            "order",
            method,
            len(cases),
            ties[method],
            f"{total:.2f}",
            f"{100 * total / len(cases):.2f}",
        )
