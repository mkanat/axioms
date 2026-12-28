"""Find the shortest possible deduction for a particular token judgment."""

from __future__ import annotations

from collections import Counter, deque
from itertools import combinations, pairwise
from typing import TYPE_CHECKING

from ai.inference.experiments.compression.tokens.basis import (
    incident,
    neighbors,
    reduce_facts,
)

if TYPE_CHECKING:
    from collections.abc import Sequence


def graph(n: int, values: Sequence[int]) -> list[list[int]]:
    """Record all observed incident comparisons, with two arcs for each tie."""
    edges: list[list[int]] = [[] for _ in values]
    for group in incident(n):
        for i, j in combinations(group, 2):
            if values[i] <= values[j]:
                edges[i].append(j)
            if values[j] <= values[i]:
                edges[j].append(i)
    return edges


def alternative(edges: list[list[int]], start: int, end: int) -> list[int]:
    """Return a shortest chain without using the question in either direction."""
    parent = {start: start}
    queue = deque([start])
    while queue:
        p = queue.popleft()
        for q in edges[p]:
            if q in parent or (p == start and q == end):
                continue
            parent[q] = p
            if q == end:
                path = [q]
                while path[-1] != start:
                    path.append(parent[path[-1]])
                return path[::-1]
            queue.append(q)
    return []


def distribution(n: int, values: Sequence[int]) -> tuple[Counter[int], list[int]]:
    """Count necessary judgments at key zero and all others by shortest proof."""
    edges = graph(n, values)
    adjacent = neighbors(n, values)
    # Any two nonconsecutive entries have a direct two-step chain.
    counts: Counter[int] = Counter({2: n * (n - 1) * (n - 2) // 2 - len(adjacent)})
    longest: list[int] = []
    # In a strict sheet the covers are exactly the necessary judgments.
    # For small sheets and ties, check every adjacent comparison directly.
    basis = reduce_facts(n, adjacent)
    strict = not any(f.equal for f in adjacent)
    skip = set(basis.facts) if strict and n > 15 else set()
    for fact in adjacent:
        if fact in skip:
            counts[0] += 1
            continue
        # In a consistent sheet a strict comparison cannot have a reverse
        # proof, and a proof of a tie can always be reversed.
        path = alternative(edges, fact.first, fact.second)
        if not path:
            counts[0] += 1
            continue
        if (all(i in edges[j] for i, j in pairwise(path))) != fact.equal:
            raise AssertionError("The alternate proof gave a different answer")
        counts[len(path) - 1] += 1
        if len(path) > len(longest):
            longest = path
    if strict and counts[0] != len(basis.facts):
        raise AssertionError("A strict comparison was misclassified")
    if len(longest) > n:
        raise AssertionError("A shortest proof exceeded the cycle bound")
    return counts, longest
