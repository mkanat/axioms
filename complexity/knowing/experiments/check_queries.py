"""Exact finite checks for the smaller CLIQUE query bound."""

from __future__ import annotations

from collections.abc import Callable
from itertools import combinations, product
from math import isqrt

from .check import equal, require

type Table = tuple[bool, ...]
type Gate = Callable[[tuple[bool, ...]], bool]


def gate(
    sets: tuple[tuple[int, ...], ...], edges: tuple[tuple[bool, ...], ...]
) -> bool:
    """All ordered pairs, including loops, of an allowed vertex set."""
    return any(all(edges[i][j] for i in u for j in u) for u in sets)


def model() -> None:
    """Compare the encodings with direct decisions, including the empty cases."""
    vertices = range(4)
    pairs = tuple(combinations(vertices, 2))
    for values in product((False, True), repeat=len(pairs)):
        present = {pair for pair, bit in zip(pairs, values, strict=True) if bit}
        edges = tuple(
            tuple(i == j or (min(i, j), max(i, j)) in present for j in vertices)
            for i in vertices
        )
        for m in range(5):
            best = max(
                k
                for k in range(m + 1)
                if any(
                    set(combinations(u, 2)) <= present
                    for u in combinations(range(m), k)
                )
            )
            for k in range(6):
                equal(gate(tuple(combinations(range(m), k)), edges), k <= best)
    count = 0
    for truth in product((False, True), repeat=16):
        if any(
            bit and not truth[s | (1 << i)]
            for s, bit in enumerate(truth)
            for i in vertices
        ):
            continue
        count += 1
        sets = tuple(
            tuple(i for i in vertices if s >> i & 1)
            for s, bit in enumerate(truth)
            if bit
        )
        for s in range(16):
            rows = tuple((bool(s >> i & 1),) * 4 for i in vertices)
            equal(gate(sets, rows), truth[s])
    equal(count, 168)
    print(
        "All 64 graphs, 5 padded sizes, 6 thresholds and 168 monotone functions of four bits"
    )


def covers() -> None:
    """Every family of distinct nonempty labels on four objects, r = 2."""
    required = {1 << i | 1 << j for i, j in product(range(4), repeat=2)}
    count = 0
    for family in range(1, 1 << 15):
        labels = [s for s in range(1, 16) if family >> (s - 1) & 1]
        if not all(any(t & s == t for s in labels) for t in required):
            continue
        count += 1
        b = isqrt(len(labels) - 1) + 1
        for remaining in range(1, 16):
            sizes = [(s & remaining).bit_count() for s in labels]
            require(sum(c**2 for c in sizes) >= remaining.bit_count() ** 2)
            require(b * max(sizes) >= remaining.bit_count())
        left = 15
        for _ in range(3):
            old = left.bit_count()
            for _ in range(b):
                left &= ~max(labels, key=lambda s: (s & left).bit_count())
            require(2 * left.bit_count() <= old)
        equal(left, 0)
    print(f"{count} covering families among 32767, all nonempty remainders")


# Tables on three rows and three symbols. A point is encoded by a bit mask.
WIDTH = 2
POINTS = range(1 << 9)
WEIGHTS = tuple(3 ** (9 - y.bit_count()) for y in POINTS)
TOTAL = 4**9
POSITIVES = tuple(
    sum(1 << (3 * i + (a * i + b) % 3) for i in range(3))
    for a, b in product(range(3), repeat=2)
)


def triggers(test: Table) -> Table:
    """Find all triggers at width two and error 1/5 by exact enumeration."""
    chosen = []
    for t in POINTS:
        if t.bit_count() > WIDTH:
            continue
        miss = sum(WEIGHTS[y] for y in POINTS if not test[t | y])
        if 5 * miss <= TOTAL:
            unforced = sum(WEIGHTS[y] for y in POINTS if t & y == t and not test[y])
            require(unforced <= miss)
            chosen.append(t)
    out = tuple(any(y & t == t for t in chosen) for y in POINTS)
    wrong = sum(WEIGHTS[y] for y in POINTS if out[y] and not test[y])
    require(5 * wrong <= len(chosen) * TOTAL)
    return out


def shared() -> None:
    """Reuse two answers and check both implications after every gate."""
    equal(sum(WEIGHTS), TOTAL)
    equal(len(set(POSITIVES)), 9)
    for c in POINTS:
        if c.bit_count() <= WIDTH:
            require(
                3 ** c.bit_count() * sum(c & p == c for p in POSITIVES)
                <= len(POSITIVES)
            )
    wires = [tuple(bool(y >> i & 1) for y in POINTS) for i in range(9)]
    approx = wires.copy()
    lost: set[int] = set()
    added: set[int] = set()

    def step(fn: Gate) -> None:
        def run(source: list[Table]) -> Table:
            return tuple(fn(tuple(w[y] for w in source)) for y in POINTS)

        actual, intermediate = run(wires), run(approx)
        replacement = triggers(intermediate)
        lost.update(p for p in POSITIVES if intermediate[p] and not replacement[p])
        added.update(y for y in POINTS if replacement[y] and not intermediate[y])
        wires.append(actual)
        approx.append(replacement)
        for f, g in zip(wires, approx, strict=True):
            require(all(p in lost or not f[p] or g[p] for p in POSITIVES))
            require(all(y in added or not g[y] or f[y] for y in POINTS))

    step(lambda z: any(z[3:9]))
    step(
        lambda z: gate(
            ((0, 1, 2),), ((True, z[0], z[3]), (z[0], True, z[6]), (z[3], z[6], True))
        )
    )
    step(
        lambda z: gate(
            ((0, 1), (0, 2)),
            ((z[9], z[10], z[1]), (z[10], True, False), (z[1], False, True)),
        )
    )
    step(lambda z: z[10] or z[11])
    missed = sum(wires[-1][p] and not approx[-1][p] for p in POSITIVES)
    wrong = sum(WEIGHTS[y] for y in POINTS if approx[-1][y] and not wires[-1][y])
    equal(missed, 1)
    equal(wrong, 3**6 * 4**2)
    print(
        f"Four shared gates, 512 tables. Misses {missed}/9, false-positive mass {wrong}/{TOTAL}"
    )


if __name__ == "__main__":
    model()
    covers()
    shared()
