"""Compute all induced clique numbers in a small two-part discard construction."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product

from .check import equal, require
from .check_two_banks import subcliques

type Cells = tuple[int, ...]
type State = tuple[int, int, int]

CHILDREN = tuple(product(range(2), repeat=2))
OPTIONS = tuple(product(range(-1, 2), range(2), range(2)))
SIZE = len(CHILDREN) + len(OPTIONS)
CAP = len(CHILDREN) + 2


def accepts(first: State, second: State, *, anchor: bool) -> bool:
    """Compare selector states in distinct groups."""
    i, a, _ = first
    j, b, value = second
    if i == j:
        return False
    if i < 0:
        return not anchor or value == j * a
    return a == b


def graph(marks: Cells, *, anchor: bool, prime: int = 2) -> Cells:
    """One child vertex per two-bit index and one slot per group."""
    options = tuple(product(range(-1, 2), range(2), range(prime)))
    g = [0] * (len(CHILDREN) + len(options))

    def add(i: int, j: int) -> None:
        g[i] |= 1 << j
        g[j] |= 1 << i

    for x, y in combinations(range(len(CHILDREN)), 2):
        add(x, y)
    for x, y in combinations(range(len(options)), 2):
        if accepts(options[x], options[y], anchor=anchor):
            add(x + len(CHILDREN), y + len(CHILDREN))
    for j, (a, b) in enumerate(CHILDREN):
        i = marks[j]
        for h, (coord, x, z) in enumerate(options, len(CHILDREN)):
            if coord != i or (a + i * b) % prime != (x + z) % prime:
                add(j, h)
    return tuple(g)


def induced(g: Cells) -> bytearray:
    """Use the deletion recursion independently of the recovery strategy."""
    best = bytearray(1 << len(g))
    for s in range(1, len(best)):
        v = s & -s
        rest = s ^ v
        best[s] = max(best[rest], 1 + best[rest & g[v.bit_length() - 1]])
    return best


def witnesses(marks: Cells) -> Cells:
    """Attempt all ways to specify one child for omission."""
    picks = []
    for t, (a, b) in enumerate(CHILDREN):
        if any(
            j != t and (x ^ (marks[j] * y)) == (a ^ (marks[j] * b))
            for j, (x, y) in enumerate(CHILDREN)
        ):
            continue
        remaining = ((1 << len(CHILDREN)) - 1) ^ (1 << t)
        for state in ((-1, b, 0), (0, a, 0), (1, a, b)):
            remaining |= 1 << (len(CHILDREN) + OPTIONS.index(state))
        picks.append(remaining)
    return tuple(picks)


def unanchored(prime: int) -> int:
    """Count cases exceeding the cap with unrestricted projection labels."""
    total = 0
    for marks in product(range(2), repeat=len(CHILDREN)):
        allowed = graph(marks, anchor=True, prime=prime)
        free = graph(marks, anchor=False, prime=prime)
        require(not any(subcliques(allowed, CAP + 1)))
        total += any(subcliques(free, CAP + 1))
    return total


def main() -> None:
    """Check every marking and retained subset, and remove the anchor check."""
    counts: Counter[int] = Counter()
    succeeds = 0
    for marks in product(range(2), repeat=len(CHILDREN)):
        numbers = induced(graph(marks, anchor=True))
        counts.update(numbers)
        picks = witnesses(marks)
        for w in picks:
            equal(numbers[w], CAP, w)
            equal(w.bit_count(), CAP)
        succeeds += sum(any((w & x) == w for w in picks) for x in range(len(numbers)))
    equal(max(counts), CAP)
    equal(counts.total(), 1 << (SIZE + len(CHILDREN)))
    require(0 < succeeds <= counts[CAP])
    # Every binary pair of output symbols is a word in the toy code.
    # The three-element field supplies assignments outside the code.
    binary, ternary = unanchored(2), unanchored(3)
    equal(binary, 0)
    require(ternary > 0)
    print("All masks by maximum clique size", sorted(counts.items()))
    print(
        "Explicit recoveries, oversized binary and ternary controls",
        succeeds,
        binary,
        ternary,
    )


if __name__ == "__main__":
    main()
