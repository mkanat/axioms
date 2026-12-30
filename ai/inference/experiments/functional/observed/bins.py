"""Measure the number of levels that human mean ratings require."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations, pairwise

from ai.inference.experiments.functional.observed.ratings import CACHE, FILES, ties

PAIRS = tuple(combinations(range(120), 2))


def minimum_levels(values: list[int]) -> int:
    """Merge ties and assign levels in increasing rank order, preserving row comparisons."""
    groups: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for pair, value in zip(PAIRS, values, strict=True):
        groups[value].append(pair)
    previous = [0] * 120
    reconstructed: dict[tuple[int, int], int] = {}
    for key in sorted(groups):
        neighbors: dict[int, set[int]] = defaultdict(set)
        for a, b in groups[key]:
            neighbors[a].add(b)
            neighbors[b].add(a)
        unseen = set(neighbors)
        while unseen:
            stack = [unseen.pop()]
            component = set(stack)
            while stack:
                for other in neighbors[stack.pop()] & unseen:
                    component.add(other)
                    unseen.remove(other)
                    stack.append(other)
            height = 1 + max(previous[a] for a in component)
            for a in component:
                previous[a] = height
        for a, b in groups[key]:
            if previous[a] != previous[b]:
                raise ValueError("lost a tie")
            reconstructed[(a, b)] = previous[a]
    # Verify comparisons separately by checking every pair of adjacent sorted levels in every row.
    for a in range(120):
        ordered = sorted(
            {
                (v, reconstructed[p])
                for p, v in zip(PAIRS, values, strict=True)
                if a in p
            }
        )
        if any(x >= y or p >= q for (x, p), (y, q) in pairwise(ordered)):
            raise ValueError("comparison changed")
    return max(previous)


def best_thresholds(values: list[int]) -> tuple[int, list[int]]:
    """Find 16 contiguous intervals minimizing ties over all questions."""
    q = 1 + max(values)
    counts = [[0] * 120 for _ in range(q)]
    for (a, b), v in zip(PAIRS, values, strict=True):
        counts[v][a] += 1
        counts[v][b] += 1
    # Cost of a single interval [lo,hi).
    costs = [[0] * (q + 1) for _ in range(q)]
    for lo in range(q):
        row = [0] * 120
        for hi in range(lo + 1, q + 1):
            row = [a + b for a, b in zip(row, counts[hi - 1], strict=True)]
            costs[lo][hi] = sum(v * (v - 1) // 2 for v in row)
    # Track each optimal prefix partition by its exclusive upper endpoints.
    prefixes: dict[int, tuple[int, list[int]]] = {0: (0, [])}
    for k in range(1, 17):
        prefixes = {
            hi: min(
                (cost + costs[lo][hi], [*cuts, hi])
                for lo, (cost, cuts) in prefixes.items()
                if lo < hi
            )
            for hi in range(k, q + 1)
        }
    count, ends = prefixes[q]
    if ties([sum(v >= x for x in ends) for v in values]) != count:
        raise ValueError("incorrect threshold count")
    return count, ends


if __name__ == "__main__":
    print("domain,minimum_levels,optimal_added_ties,upper_ends_exclusive")
    for name in FILES:
        exact = [
            int(v) for v in (CACHE / f"{name}.txt").read_text(encoding="utf-8").split()
        ]
        optimum, boundaries = best_thresholds(exact)
        print(
            name,
            minimum_levels(exact),
            optimum - ties(exact),
            " ".join(map(str, boundaries)),
            sep=",",
        )
