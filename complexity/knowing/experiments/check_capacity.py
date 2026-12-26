"""Finite checks of the dimension bounds on sparse decision trees."""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import combinations, permutations, starmap
from math import comb

from .check import equal, require


def order_counts() -> None:
    """Compare assignments with equal totals under every priority order."""
    checks = 0
    for sample in combinations(range(16), 6):
        seen: dict[tuple[tuple[int, int], ...], tuple[int, ...]] = {}
        for order in permutations(range(4)):
            labels = tuple(next((i for i in order if x >> i & 1), -1) for x in sample)
            counts = tuple(sorted(Counter(labels).items()))
            equal(seen.setdefault(counts, labels), labels)
            checks += 1
    equal(checks, 192192)
    print(f"{checks} orders and samples checked")


def supports(sample: tuple[int, ...], width: int) -> list[int]:
    """Read one address simultaneously on all tables."""
    return [
        sum(1 << i for i, x in enumerate(sample) if x >> j & 1) for j in range(width)
    ]


def par_patterns(keys: list[int], full: int, depth: int) -> set[int]:
    """Enumerate all Boolean functions on every tuple of parallel reads."""
    patterns: set[int] = set()
    for chosen in combinations(keys, depth):
        parts = {full}
        for a in chosen:
            parts = {s & b for s in parts for b in (a, full ^ a)} - {0}
        current = {0}
        for part in parts:
            current |= {v | part for v in current}
        patterns.update(current)
    return patterns


def exact_patterns(sample: tuple[int, ...], width: int) -> int:
    """Compute both families on a fixed sample, allowing repeated tests."""
    keys = supports(sample, width)
    n = len(sample)
    full = (1 << n) - 1
    adaptive = {0, full}
    remaining = max(x.bit_count() for x in sample)
    strict = 0
    for depth in range(width + 1):
        parallel = par_patterns(keys, full, depth)
        require(parallel <= adaptive)
        if depth <= 1:
            equal(adaptive, parallel)
        strict += int(len(parallel) < len(adaptive))
        if depth == width:
            equal(len(parallel), 1 << n)
        if len(adaptive) == 1 << n:
            v, e = parameters(depth, remaining)
            require(n <= min(2 + 28 * e, e + 62 * v))
        if len(adaptive) < 1 << n:
            adaptive = {
                ((full ^ a) & left) | (a & right)
                for a in keys
                for left in adaptive
                for right in adaptive
            }
    return strict


def examples() -> None:
    """Find cases where seeing the first answer changes the possibilities."""
    count = strict = 0
    for n in range(1, 7):
        for sample in combinations(range(8), n):
            strict += exact_patterns(sample, 3)
            count += 1
    require(strict > 0)
    print(f"{count} fixed samples, {strict} strict inclusions at some depth")


def parameters(q: int, k: int) -> tuple[int, int]:
    """Evaluate the two binomial sums without floating point logs."""
    v = e = 0
    for t in range(min(q, k) + 1):
        v += comb(q, t)
        if t:
            e += comb(q, t) * (k + 1 - t).bit_length()
    return v, e


def gain(height: int, marks: int) -> int:
    """Calculate the number of labels at one internal node."""
    allowance = (marks - 1) // height + 1 - marks // (height + 1)
    require(allowance >= 1)
    return allowance.bit_length() - 1


@cache
def labels(q: int, k: int) -> int:
    """Count the constructed sample recursively."""
    if q == 0 or k == 0:
        return 0
    return gain(q, k) + labels(q - 1, k) + labels(q - 1, k - 1)


def budgets() -> None:
    """Compare the closed estimates to the construction at many budgets."""
    for q in range(65):
        for k in range(129):
            v, e = parameters(q, k)
            n = labels(q, k)
            require(e <= n + 11 * v)
            require(n <= e + 62 * v)
            if 4 * k <= q:
                require(e <= 2 * v)
            elif q and k:
                h = sum(parameters(j, k)[0] - 1 for j in range(1, q + 1))
                require(h <= 5 * v)
    for q, k in [(8, 256), (10, 10240), (16, 1 << 20), (32, 1 << 32)]:
        v, e = parameters(q, k)
        n = labels(q, k)
        upper = v + q * k.bit_length() + q * (2 * q + 13)
        require(upper < n)
        print(f"{q=} {k=} adaptive >= {n}, <= {e + 62 * v}; parallel <= {upper}")
    equal(labels(10, 10240), 10902)
    equal(parameters(10, 10240), (1024, 14322))


type Path = tuple[int, ...]
type Address = tuple[Path, int]
type Label = tuple[Path, int]


def layout(q: int, k: int, path: Path = ()) -> dict[Path, int]:
    """List all internal nodes and the number of labels placed at each."""
    if q == 0 or k == 0:
        return {}
    return (
        {path: gain(q, k)}
        | layout(q - 1, k, (*path, 0))
        | layout(q - 1, k - 1, (*path, 1))
    )


def table(label: Label, nodes: dict[Path, int]) -> set[Address]:
    """Mark all right-turn addresses and the subsets containing this label."""
    p, i = label
    marks = {(p, a) for a in range(1 << nodes[p]) if a >> i & 1}
    for t, direction in enumerate(p):
        if direction:
            prefix = p[:t]
            marks.update((prefix, a) for a in range(1 << nodes[prefix]))
    return marks


def program(nodes: dict[Path, int], desired: dict[Label, int]) -> dict[Path, Address]:
    """Choose one query at each internal node for the given truth table."""
    return {
        p: (p, sum(1 << i for i in range(r) if sum(p) % 2 != desired[(p, i)]))
        for p, r in nodes.items()
    }


def observe(tree: dict[Path, Address], marks: set[Address]) -> int:
    """Traverse with only membership questions. Return the final parity."""
    p: Path = ()
    while p in tree:
        p = (*p, int(tree[p] in marks))
    return sum(p) % 2


def exhaustive(q: int, k: int) -> int:
    """Test every classification by executing the actual queries."""
    nodes = layout(q, k)
    points = [(p, i) for p, r in nodes.items() for i in range(r)]
    equal(len(points), labels(q, k))
    tables = [table(x, nodes) for x in points]
    require(all(len(s) <= k - k // (q + 1) for s in tables))
    for y in range(1 << len(points)):
        desired = {x: (y >> i) & 1 for i, x in enumerate(points)}
        tree = program(nodes, desired)
        got = sum(observe(tree, s) << i for i, s in enumerate(tables))
        equal(got, y)
    return 1 << len(points)


def mixed() -> None:
    """Use only two bit positions per group and enumerate all truth tables."""
    q, b = 3, 2
    raw = [x for x in range(1 << q) if x.bit_count() > 1]
    base = q * b
    tables = [
        {(i, a) for a in range(1 << b) if a >> j & 1}
        for i in range(q)
        for j in range(b)
    ]
    tables.extend(
        {(i, a) for i in range(q) if x >> i & 1 for a in range(1 << b)} for x in raw
    )
    equal(max(map(len, tables)), q * 2**b)
    for y in range(1 << len(tables)):
        queries = [(i, (y >> (i * b)) & ((1 << b) - 1)) for i in range(q)]
        result = {x: (y >> (base + j)) & 1 for j, x in enumerate(raw)}
        for j, s in enumerate(tables):
            word = sum(int(query in s) << i for i, query in enumerate(queries))
            equal(result.get(word, int(word != 0)), (y >> j) & 1)
    print(f"{1 << len(tables)} parallel classifications")


def walsh() -> None:
    """Answer every mask on all six-bit strings in three two-bit blocks."""
    width = 6
    for y in range(1 << width):
        table = {
            (i, a)
            for i in range(0, width, 2)
            for a in range(4)
            if (a & (y >> i)).bit_count() % 2
        }
        for x in range(1 << width):
            got = sum((i, (x >> i) % 4) in table for i in range(0, width, 2)) % 2
            equal(got, (x & y).bit_count() % 2)
    print(f"{1 << (2 * width)} parity answers")


def main() -> None:
    """Check combinatorial bounds and run the constructed programs."""
    order_counts()
    examples()
    budgets()
    total = sum(starmap(exhaustive, [(1, 16), (2, 15), (3, 10), (4, 7), (5, 5)]))
    print(f"{total} adaptive classifications")
    mixed()
    walsh()


if __name__ == "__main__":
    main()
