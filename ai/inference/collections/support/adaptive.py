"""Rule out nine adaptive questions on four Entities, allowing all Collections."""

from __future__ import annotations

from functools import cache
from itertools import combinations, permutations, product

# The disjoint pairs of differences are (0, 1), (2, 3), (4, 5).
INDICES = range(6)
QUESTIONS = tuple((i, j) for i, j in combinations(INDICES, 2) if i // 2 != j // 2)
ORDERS = tuple(permutations(INDICES))
PATTERNS = tuple(
    s
    for s in product((-1, 0, 1), repeat=6)
    if 1 in s and -1 in s and s.index(1) < s.index(-1)
)


def sheet(order: tuple[int, ...]) -> int:
    """Return the twelve answers for this descending order of differences."""
    return sum(
        1 << bit
        for bit, (i, j) in enumerate(QUESTIONS)
        if order.index(i) < order.index(j)
    )


SHEETS = tuple(sheet(order) for order in ORDERS) * 2
INPUTS = frozenset(range(len(SHEETS)))


def test(pattern: tuple[int, ...]) -> frozenset[int]:
    """Select inputs with positive answer in the small-perturbation limit."""
    selected: set[int] = set()
    for i, order in enumerate(ORDERS):
        if next(pattern[j] for j in order if pattern[j]) > 0:
            selected.add(i)
        if next(pattern[j] for j in reversed(order) if pattern[j]) < 0:
            selected.add(i + len(ORDERS))
    return frozenset(selected)


TESTS = tuple(map(test, PATTERNS))


def count(inputs: frozenset[int]) -> int:
    """Count distinct target sheets represented by the surviving inputs."""
    return len({SHEETS[i] for i in inputs})


def possible(inputs: frozenset[int], depth: int) -> bool:
    """Try every available test, starting with the larger child."""
    size = count(inputs)
    if size <= 1:
        return True
    if size > 2**depth:
        return False
    return search(inputs, depth)


@cache
def search(inputs: frozenset[int], depth: int) -> bool:
    """Store only states small enough for a decision tree of this depth."""
    for query in TESTS:
        left, right = inputs & query, inputs - query
        if len(left) < len(right):
            left, right = right, left
        if possible(left, depth - 1) and possible(right, depth - 1):
            return True
    return False


if __name__ == "__main__":
    print(len(INPUTS), "inputs,", count(INPUTS), "sheets,", len(TESTS), "tests")
    print("Can nine questions suffice on these inputs?", possible(INPUTS, 9))
