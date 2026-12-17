"""Check the symmetry correction, every kind of leaf and both code directions."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import groupby
from math import comb, factorial
from random import Random
from typing import TYPE_CHECKING

from . import probes, symmetry, symmetry_path, symmetry_tail
from .check import equal
from .digits import require
from .joint_degrees import System
from .matrix import mirror, permute, unpack, upper
from .parity_graphs import extend
from .symmetry_storage import Book
from .tied_rows import Leaf

if TYPE_CHECKING:
    from .palette import Graph

type Triple = tuple[int, int, Fraction]
type Table = tuple[int, ...]
CUTOFF = 4
BOUND = 400


def _sample(n: int, rng: Random) -> Graph:
    return tuple(mirror(unpack(rng.getrandbits(comb(n, 2)), upper(n))))


def _parts(test: System, k: int) -> Triple:
    return (
        symmetry.mass(test),
        symmetry_tail.early(test, k),
        symmetry_tail.tail(test, k),
    )


def _children(old: System, prefix: Table, m: int, k: int) -> list[tuple[Table, Triple]]:
    end = len(prefix) + m
    c = old.answers[len(prefix)]
    q = 1 << (old.k - 1)
    results = []
    for z in range(m + 1):
        part = (*prefix, *([c] * (m - z)), *([c + q] * z))
        child = System(
            old.rows, part + old.answers[end:], old.k, (1 << old.n) - (1 << end)
        )
        results.append((part, _parts(child, k)))
    return results


def _column(
    labels: Table, j: int, k: int, stats: Counter[str]
) -> tuple[Triple, Triple]:
    q = 1 << (j - 1)
    old = tuple(sorted(c % q for c in labels))
    seen = Counter(c % (q * 2) for c in labels)
    test = System(probes.inputs(old, j), old, j, (1 << len(labels)) - 1)
    initial = current = _parts(test, k)
    prefix: Table = ()
    for c, cls in groupby(old):
        m = len(tuple(cls))
        parts = _children(test, prefix, m, k)
        for i, value in enumerate(current):
            equal(sum(comb(m, z) * t[i] for z, (_, t) in enumerate(parts)), value)
        prefix, current = parts[seen[c + q]]
        stats["splits"] += 1
    return initial, current


def splits() -> None:
    """Check additivity, root reserves, rank transitions and terminal coverage."""
    rng = Random(23)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable examples
    stats: Counter[str] = Counter()
    for n in range(7, 14):
        k = 2 * n // 5 + 1
        for i in range(12):
            labels, h = probes.trace(_sample(n, rng) if i else (0,) * n, k)
            prior = None
            for j in range(1, h + 1):
                first, last = _column(labels, j, k, stats)
                if prior is None:
                    equal(first[0], symmetry.root(n))
                    require(
                        first[0] - first[1] - first[2] >= symmetry_tail.root(n, k),
                        "Insufficient starting reserve",
                    )
                else:
                    equal(prior[:2], first[:2])
                    require(prior[2] >= first[2], "Insufficient rank reserve")
                    stats["changes"] += 1
                prior = last
            if prior is None:
                raise ValueError("Missing table")
            d = sum(x for x in Counter(labels).values() if x > 1)
            if h < k or d > CUTOFF:
                require(prior[0] <= prior[1] + prior[2], "Uncovered failed leaf")
                stats["excluded"] += 1
            else:
                equal(prior[1:], (0, 0))
                stats["terminal"] += 1
    print("Split checks", stats)


def _leaf(test: System) -> Leaf:
    leaf = Leaf(test)
    count = sum(case.size for _, _, case in leaf.cases())
    equal(count * leaf.divisor, symmetry.mass(test))
    return leaf


def orbits() -> None:
    """Check all four-vertex shapes, then every terminal pattern of ties."""
    rng = Random(101)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable examples
    for n in range(1, 8):
        test = System((0,) * n, (0,) * n, 0)
        equal(symmetry.root(n), symmetry.mass(test))
        if n <= CUTOFF:
            leaf = _leaf(test)
            ranks = set()
            for i in range(1 << comb(n, 2)):
                g = tuple(mirror(unpack(i, upper(n))))
                rank, order = leaf.save(g)
                equal(leaf.load(rank), permute(g, order))
                ranks.add(rank)
            equal(ranks, set(range([0, 1, 2, 4, 11][n])))
    seen = set()
    for n in range(5, 16):
        for _ in range(300):
            g = _sample(n, rng)
            labels, j = probes.trace(g, 6)
            g = permute(g, tuple(sorted(range(n), key=labels.__getitem__)))
            labels = tuple(sorted(labels))
            test = System(probes.inputs(labels, j), labels, j)
            sizes = tuple(sorted(map(len, symmetry.classes(test))))
            if sizes in seen or sum(sizes) > CUTOFF:
                continue
            leaf = _leaf(test)
            rank, order = leaf.save(g)
            equal(leaf.load(rank), permute(g, order))
            seen.add(sizes)
    equal(seen, {(), (2,), (3,), (4,), (2, 2)})
    print("Tie patterns", sorted(seen))


def storage() -> None:
    """Check the permutation witness on stops, tied tables and regular intervals."""
    rng = Random(502)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable examples
    tested: Counter[str] = Counter()
    limit = 3
    for n in range(5, 17):
        book = Book(n)
        seen: Counter[str] = Counter()
        for i in range(64):
            g = _sample(n, rng) if i else extend(_sample(n - 1, rng), 0)
            labels, j = probes.trace(g, book.k)
            d = sum(x for x in Counter(labels).values() if x > 1)
            kind = f"stop{j}" if j < book.k else "extra" if d > CUTOFF else f"leaf{d}"
            seen[kind] += 1
            if seen[kind] > limit:
                continue
            digit, order = book.save(g)
            equal(book.load(digit.value), permute(g, order))
            tested[kind] += 1
    print("Storage", tested)


def messages() -> None:
    """Check both endpoints and one interior message without a shared memo table."""
    rng = Random(505)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable examples
    n = 40
    total = symmetry_path.count(n)
    require(total > 1, "Empty message code")
    for message in (total // 2, 0, total - 1):
        graph = symmetry_path.send(n, message)
        symmetry_path.width.cache_clear()
        order = tuple(rng.sample(range(n), n))
        equal(symmetry_path.receive(permute(graph, order)), message)
    print("Message round trips", n, total.bit_length())


def prices() -> None:
    """Compare the costs with the first two terms using integers."""
    for n in (40, 64, 100, 128, 160, 200, 320, BOUND):
        m = comb(n, 2)
        unit = 1 << (m - n)
        scale = 10**6
        baseline = (1 << m) + 4 * m * unit
        loss = baseline - symmetry_path.count(n) * factorial(n)
        excess = Book(n).size * factorial(n) - baseline
        print(
            "Millionths of 2^(M-n)/n!", n, loss * scale // unit, excess * scale // unit
        )
        if n == BOUND:
            require(
                0 < loss * 1000 < 4 * m * unit, "Message correction below 99.9 percent"
            )
            equal(loss * scale // unit, 252650798)
            equal(excess * scale // unit, 354688535)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prices",
        action="store_true",
        help="Include both integer counts through 400 vertices",
    )
    args = parser.parse_args()
    orbits()
    splits()
    storage()
    messages()
    if args.prices:
        prices()
