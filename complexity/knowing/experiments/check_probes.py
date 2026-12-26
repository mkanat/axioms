"""Finite checks for A Binomial Bound for Sparse Oracles."""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import product
from math import comb

from .check import equal, require

# Binary strings and sets are bit masks. Bit zero is the first reply.
type Tree = tuple[tuple[int, ...], ...]


def sign(raw: int) -> int:
    """Return one for even parity and minus one for odd."""
    return 1 - 2 * (raw.bit_count() & 1)


@cache
def small(q: int, k: int) -> list[int]:
    """Enumerate strings of weight at most k for small examples."""
    return [y for y in range(1 << q) if y.bit_count() <= k]


def branch(tree: Tree, y: int) -> list[int]:
    """List all addresses along a supplied history."""
    return [row[y % (1 << j)] for j, row in enumerate(tree)]


def run(tree: Tree, active: int) -> tuple[int, int]:
    """Follow only the real path. Keep every address visited."""
    y = visited = 0
    for j, row in enumerate(tree):
        bit = 1 << row[y]
        require(visited & bit == 0)
        visited |= bit
        y |= int(bool(active & bit)) << j
    return y, visited


def expansion(tree: Tree, cap: int, out: int) -> list[Counter[int]]:
    """Construct the signed terms without consulting the oracle."""
    q = len(tree)
    rows: list[Counter[int]] = [Counter() for _ in range(1 << q)]
    for y in small(q, cap):
        path = branch(tree, y)
        answer = sign((out >> y) & 1)
        for z in small(q, cap):
            if not z & y:
                t = sum(1 << a for j, a in enumerate(path) if (y | z) >> j & 1)
                rows[y][t] += answer * sign(z)
    return rows


def read(row: Counter[int], table: int) -> int:
    """Select exactly the labels contained in the hidden table."""
    return sum(v for u, v in row.items() if u & table == u)


def paths() -> None:
    """Try every three-question tree with four addresses and no repeats."""
    counts = savings = 0
    for nodes in product(range(4), repeat=7):
        tree = (nodes[:1], nodes[1:3], nodes[3:])
        if any(len(set(branch(tree, y))) != len(tree) for y in range(8)):
            continue
        out = (sum((j + 1) * x for j, x in enumerate(nodes)) * 117) % 256
        table_by_cap = [expansion(tree, h, out) for h in range(4)]
        for active in range(16):
            actual, _ = run(tree, active)
            visits = {
                run(tree, submask)[1] & active
                for submask in range(16)
                if submask & active == submask
            }
            cap = max(x.bit_count() for x in visits)
            family = {u for u in range(16) if any(u & v == u for v in visits)}
            rows = table_by_cap[cap]
            for y, row in enumerate(rows):
                expected = sign((out >> actual) & 1) if y == actual else 0
                equal(read(row, active), expected, nodes, active, y)
                equal(sum(v for u, v in row.items() if u in family), expected)
                counts += 1
            savings += cap < active.bit_count()
    print(f"Adaptive path checks {counts}, tables with a smaller local cap {savings}")

    # Asking A, then B after no and C after yes. A and B are marked.
    tree = ((0,), (1, 2))
    actual, _ = run(tree, 3)
    equal(actual, 1)
    equal([read(r, 3) for r in expansion(tree, 1, 0)], [-1, 1, 0, 0])
    equal([read(r, 3) for r in expansion(tree, 2, 0)], [0, 1, 0, 0])


def gram_test() -> None:
    """Two stored bits, four possible hidden columns. Score every Walsh column."""
    m = 128
    possible = 4
    tree = ((0,), (1, 1))
    features: list[Counter[int]] = []
    for i in range(m):
        out = sum(((i & y).bit_count() & 1) << y for y in range(4))
        row: Counter[int] = Counter()
        for piece in expansion(tree, 2, out):
            row.update(piece)
        features.append(row)
    gram = [[sum(a[t] * b[t] for t in range(4)) for b in features] for a in features]
    diag = sum(gram[i][i] for i in range(m))
    require(m > 4 * max(gram[i][i] for i in range(m)))
    scores = [
        sum(sign(y & (i ^ j)) * gram[i][j] for i, j in product(range(m), repeat=2))
        for y in range(m)
    ]
    equal(sum(scores), m * diag)
    for y in range(4):
        equal([read(v, y) for v in features], [sign(y & i) for i in range(m)])
        require(scores[y] > diag)
    missing = min(range(m), key=scores.__getitem__)
    require(scores[missing] <= diag and missing >= possible)
    print(f"Walsh scores {scores[:4]}, trace {diag}, rejected column {missing}")


def volume(q: int, k: int) -> int:
    """Count strings of weight at most k, including the empty support."""
    return sum(comb(q, i) for i in range(min(k, q) + 1))


def codes() -> None:
    """Check both capacity bounds and enumerate short words independently."""
    cutoff = 10
    for q, k in product(range(65), repeat=2):
        a, b = volume(q, k), volume(k, q)
        c = comb(q + k, k)
        d = volume(q, (k + 1) // 2)
        require(max(a, b) <= c <= a * b)
        require(a <= d**2)
        if k <= q:
            require(c <= a**2 <= d**4)
        if max(q, k) < cutoff:
            equal(a, len(small(q, k)))
            split = {
                (x % (1 << q), ((1 << k) - 1) ^ (x >> q))
                for x in range(1 << (q + k))
                if x.bit_count() == k
            }
            equal(len(split), c)
            require(all(x.bit_count() == y.bit_count() for x, y in split))
    print("Capacity comparisons", 65**2)


if __name__ == "__main__":
    paths()
    gram_test()
    codes()
