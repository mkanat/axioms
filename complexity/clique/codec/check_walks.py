"""Exhaust the local counting formulas and exercise the 100-vertex code."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb, factorial
from random import Random

from .check import equal
from .digits import bitset, ones, require
from .matrix import Basis, bits, mirror, permute, unpack, upper
from .palette import colors, tag
from .walks import Future, Level, Prefix, budget, count, fill, receive, send


def local(size: int, rows: tuple[int, ...], width: int) -> tuple[int, int]:
    """Try every linear prediction, every allowed flip and every next column."""
    length = len(rows)
    freq = Counter(rows)
    later = Future()
    head = Prefix(size, width)
    for row, m in freq.items():
        later.add(row, m)
        head.extend(row, m)
    failures = Counter()
    flips = [0, *(bitset(e) for e in combinations(range(size), 2))]
    mask = (1 << length) - 1
    for c in range(1 << width):
        pred = bitset(i for i, r in enumerate(rows) if (r & c).bit_count() % 2)
        failures.update(pred ^ (flip & mask) for flip in flips)
    ways = Counter()
    ties = Counter()
    pairs = [(i, j) for i, j in combinations(range(length), 2) if rows[i] == rows[j]]
    for assigned in range(mask + 1):
        equal(head.bad(assigned), failures[assigned])
        rhs = 0
        for v in ones(assigned):
            rhs ^= rows[v]
        ways[rhs] += 1
        ties[rhs] += sum(((assigned >> i ^ assigned >> j) & 1) == 0 for i, j in pairs)
    for rhs in range(1 << width):
        amount, twice = later.measure(rhs)
        equal(amount, ways[rhs])
        equal(twice * amount, 2 * ties[rhs])
    return mask + 1, 1 << width


def counts() -> None:
    """Test every ordered multiplicity profile of four row types up to size eight."""
    assignments = 0
    targets = 0
    for m in range(9):
        for rows in combinations_with_replacement((1, 3, 5, 7), m):
            a, t = local(8, rows, 3)
            assignments += a
            targets += t
    print("Prefix assignments and suffix targets", assignments, targets)


def completions() -> None:
    """Recover all small graphs whenever the required prefix has full rank."""
    checked = 0
    for n in range(2, 6):
        for idx in range(1 << comb(n, 2)):
            graph = tuple(mirror(unpack(idx, upper(n))))
            labels = colors(graph, n)
            for k in range(1, n):
                basis = Basis()
                pivots = []
                free = []
                for i, c in enumerate(labels):
                    if basis.insert(tag(c, k)):
                        pivots.append(i)
                    else:
                        free.append(i)
                if len(pivots) < k:
                    break
                ordered = permute(graph, (*pivots, *free))
                digit = bits(tuple(row >> k for row in ordered[k:]), upper(len(free)))
                equal(fill(colors(graph, k), k, digit.value), ordered)
                checked += 1
    print("Graph completions", checked)


def capacity(n: int, k: int) -> int:
    """Bracket the optimum independently by a permutation support estimate."""
    f = factorial(n)
    b = comb(n, 2) - f.bit_length()
    scale = 1 << ((n - 2) // 4)
    denominator = scale * (scale - n)
    require(denominator > 0, "Permutation support sum fails to converge")
    require(
        (denominator + n**2) * (1 << (f.bit_length() - 1)) < denominator * f,
        "Insufficient upper bound on the number of shapes",
    )
    require(count(n, k) >= 1 << b, "Insufficient guaranteed code space")
    return b


def audit(n: int, k: int, rank: int) -> int:
    """Inspect *all* siblings at each visited node, including those never used."""
    classes = {0: n}
    width = budget(n, k)
    copies = 1
    nodes = 0
    for j in range(1, k + 1):
        level = Level(n, k, j, classes)
        next_counts: dict[int, int] = {}
        for c, m in classes.items():
            children = list(level.choices(c, m))
            require(
                sum(b.width for b in children) * copies >= width, "Lost parent capacity"
            )
            for step in children:
                amount = copies * step.width
                if rank < amount:
                    width = amount
                    level.state = step
                    if step.size != m:
                        next_counts[c] = m - step.size
                    if step.size:
                        next_counts[c + (1 << (j - 1))] = step.size
                    break
                rank -= amount
            else:
                raise AssertionError("No child")
            nodes += 1
        classes = dict(sorted(next_counts.items()))
        copies *= level.state.mult
    equal(width, factorial(n) << n)
    equal(len(classes), n)
    return nodes


def roundtrips() -> None:
    """Test endpoints, changing tables, and independent arbitrary vertex orders."""
    rng = Random(156)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible inputs
    total = 0
    nodes = 0
    for n, k in ((43, 14), (64, 21), (100, 16), (100, 33), (101, 34)):
        available = count(n, k)
        block = 1 << comb(n - k, 2)
        width = capacity(n, k)
        values = [
            0,
            1,
            block - 1,
            block,
            1 << (width - 1),
            (1 << width) - 1,
            available - 1,
        ]
        values.extend(rng.randrange(available) for _ in range(4))
        for i, value in enumerate(values):
            graph = send(n, k, value)
            shuffled = permute(graph, tuple(rng.sample(range(n), n)))
            equal(receive(shuffled, k), value)
            if i % 3 == 0:
                nodes += audit(n, k, value // block * (factorial(n) << n))
            total += 1
    print("Shuffled round trips and sibling tests", total, nodes)


def main() -> None:
    """Run independent finite counts before the full encoders."""
    counts()
    completions()
    for n in range(43, 1000):
        capacity(n, (n + 1) // 3)
    print("Optimal at every size 43 through 999")
    equal(capacity(100, 16), 4425)
    roundtrips()


if __name__ == "__main__":
    main()
