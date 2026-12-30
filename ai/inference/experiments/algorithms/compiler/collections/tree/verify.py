"""Check tree comparisons and simple certificates on all small binary hierarchies."""

from __future__ import annotations

from functools import cache
from itertools import combinations
from typing import TYPE_CHECKING

from ai.inference.collections.decisions import coefficients
from ai.inference.experiments.algorithms.chains import Search

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.chains import Pair

type Tree = int | tuple[Tree, Tree]


def _trees(labels: tuple[int, ...]) -> list[Tree]:
    if len(labels) == 1:
        return [labels[0]]
    out: list[Tree] = []
    # Orient every node with the smaller minimum label on the left.
    for k in range(len(labels) - 1):
        for extra in combinations(labels[1:], k):
            left = (labels[0], *extra)
            right = tuple(x for x in labels if x not in left)
            out.extend((a, b) for a in _trees(left) for b in _trees(right))
    return out


@cache
def _leaves(node: Tree) -> tuple[int, ...]:
    if isinstance(node, int):
        return (node,)
    return _leaves(node[0]) + _leaves(node[1])


def _gaps(node: Tree, level: int = 0) -> list[int]:
    if isinstance(node, int):
        return []
    return [*_gaps(node[0], level + 1), level, *_gaps(node[1], level + 1)]


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a < b else (b, a)


def _check_heights(root: Tree, heights: dict[Pair, int], n: int) -> int:
    if isinstance(root, int):
        return 0
    left, right = root
    count = _check_heights(left, heights, n) + _check_heights(right, heights, n)
    a, b = _leaves(left)[0], _leaves(right)[0]
    parent = heights[_pair(a, b)]
    if not isinstance(left, tuple):
        return count + int(isinstance(right, int))
    if not isinstance(right, tuple):
        return count
    c, d = _leaves(left[1])[0], _leaves(right[1])[0]
    # (a,b) compares a to (c,d). Verify the form on symbolic cluster heights.
    row = coefficients(n, (a, (a, b), (c, d)))
    actual = [0] * (n - 1)
    for pair, v in zip(combinations(range(n), 2), row, strict=True):
        actual[heights[pair]] += v
    expected = [0] * (n - 1)
    expected[parent] = 1
    expected[heights[_pair(a, c)]] = -1
    expected[heights[_pair(b, d)]] = -1
    if actual[parent] <= 0 or actual != [actual[parent] * v for v in expected]:
        raise ValueError((root, actual, expected))
    return count


def _check(root: Tree) -> tuple[int, int]:
    leaves = _leaves(root)
    gaps = _gaps(root)
    n = len(leaves)
    pairs = list(combinations(range(n), 2))
    boundaries: dict[Pair, tuple[int, int]] = {}
    depth: dict[Pair, int] = {}
    heights: dict[Pair, int] = {}
    for pair in pairs:
        i, j = sorted(leaves.index(x) for x in pair)
        boundaries[pair] = (i, j)
        depth[pair] = min(gaps[i:j])
        heights[pair] = gaps.index(depth[pair], i, j)
    bottoms = _check_heights(root, heights, n)
    facts = []
    for p in range(n):
        for a, b in combinations((x for x in range(n) if x != p), 2):
            x = depth[_pair(p, a)]
            y = depth[_pair(p, b)]
            facts.append((p, a, b, (x < y) - (x > y)))
    graph = Search(facts)
    for x, y in combinations(pairs, 2):
        i, j = boundaries[x]
        k, end = boundaries[y]
        common = min(gaps[min(i, k) : max(j, end)])
        if graph.reachable(x, y) != (depth[y] == common) or graph.reachable(y, x) != (
            depth[x] == common
        ):
            raise ValueError((root, x, y))
    return len(pairs) - bottoms, len(pairs) - 1


def verify() -> None:
    """Check both path directions and every internal two-child test."""
    for n in range(3, 7):
        counts = [_check(tree) for tree in _trees(tuple(range(n)))]
        print(
            n, len(counts), sum(x < y for x, y in counts), max(y - x for x, y in counts)
        )


if __name__ == "__main__":
    verify()
