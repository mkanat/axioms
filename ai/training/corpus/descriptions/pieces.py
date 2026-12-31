"""Find the fewest consecutive spans of one paragraph needed to write a second row."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Sequence


class Span(NamedTuple):
    """Use positions from start through stop minus one."""

    start: int
    stop: int


def cover(source: Sequence[str], target: Sequence[str]) -> list[Span] | None:
    """Take a longest remaining prefix at each cut. Copies may overlap and recur.

    Every suffix of a witnessed span is itself witnessed. Extending the first
    span of any solution to the longest attainable prefix can remove several
    parts or shorten the following part. It never requires more parts.
    """
    parts: list[Span] = []
    j = 0
    while j < len(target):
        best = Span(0, 0)
        size = 0
        for i, word in enumerate(source):
            if word != target[j]:
                continue
            width = 1
            while (
                j + width < len(target)
                and i + width < len(source)
                and source[i + width] == target[j + width]
            ):
                width += 1
            if width > size:
                best = Span(i, i + width)
                size = width
            if j + size == len(target):
                break
        if not size:
            return None
        parts.append(best)
        j += size
    return parts


def ordered(source: Sequence[str], target: Sequence[str]) -> int | None:
    """Keep the cheapest way to end each prefix at each literal occurrence."""
    if not target:
        return 0
    rows: dict[str, list[int]] = defaultdict(list)
    for i, x in enumerate(source):
        rows[x].append(i)
    costs: dict[int, int] = dict.fromkeys(rows[target[0]], 1)
    inf = len(target) + 1
    for x in target[1:]:
        if not costs:
            return None
        # Occurrences in each row were visited in increasing order.
        prior = iter(costs.items())
        prev = next(prior, None)
        earlier = inf
        new: dict[int, int] = {}
        for i in rows[x]:
            while prev and prev[0] < i:
                earlier = min(earlier, prev[1])
                prev = next(prior, None)
            best = min(earlier + 1, costs.get(i - 1, inf))
            if best < inf:
                new[i] = best
        costs = new
    return min(costs.values(), default=None)
