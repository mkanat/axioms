"""Check finite oracle diagrams with a gate and delayed candidate refutations."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterator

# Each row is a bit mask of destinations.
type Graph = tuple[int, ...]
LAST = 4
DELAY = 5


def closure(rows: Graph) -> Graph:
    """Reflexive transitive closure by allowing one extra intermediate vertex."""
    table = [row | 1 << i for i, row in enumerate(rows)]
    for k, reached in enumerate(table):
        for i, row in enumerate(table):
            if row & (1 << k):
                table[i] |= reached
    return tuple(table)


def orders(m: int) -> Iterator[Graph]:
    """All preorders on 0,...,m with 0 least. Ties with 0 are allowed."""
    full = (1 << (m + 1)) - 1
    candidates = [
        [row for row in range(full + 1) if (row >> i) & 1] for i in range(1, m + 1)
    ]
    for rows in product(*candidates):
        order = (full, *rows)
        # Direct test of transitivity, independent of the closure algorithm.
        if all(
            not (left >> j & 1) or not (right & ~left)
            for left in order
            for j, right in enumerate(order)
        ):
            yield order


def padded(order: Graph, r: int, *, gate: bool) -> Graph:
    """Make *every* optional arrow touching an extra point available before gating."""
    full = (1 << (r + 1)) - 1
    m = len(order) - 1
    outside = full ^ ((1 << (m + 1)) - 1)
    rows = (full, *(row | outside for row in order[1:]), *((full,) * (r - m)))
    if gate:
        return (
            full,
            *(row & ~outside if i <= m else 0 for i, row in enumerate(rows) if i),
        )
    return rows


def stages(rows: Graph) -> Iterator[Graph]:
    """Refute the last spurious witness for each missing arrow at a known stage."""
    n = len(rows)
    for s in range(DELAY + 1):
        yield tuple(
            actual | sum(1 << j for j in range(n) if (i + 3 * j + i * j) % DELAY >= s)
            for i, actual in enumerate(rows)
        )


def labels(rows: Graph) -> list[int]:
    """One emission at the first miss for each ordered pair."""
    n = len(rows)
    emitted = []
    full = (1 << n) - 1
    previous = (full,) * n
    for edges in stages(rows):
        paths = closure(edges)
        for old, new in zip(previous, paths, strict=True):
            require(not new & ~old)
            # Timestamps are irrelevant once distinct. Retain multiplicities.
            lost = old & ~new
            if lost:
                require(not (new & 1))
                emitted.extend([new] * lost.bit_count())
        previous = paths
    equal(len(emitted), sum(n - row.bit_count() for row in closure(rows)))
    return emitted


def recover(order: Graph) -> int:
    """Recover the inclusion diagram just from the emitted labels."""
    count = 0
    size = len(order)
    for r in range(size - 1, size + 2):
        rows = padded(order, r, gate=True)
        emitted = labels(rows)
        count += len(emitted)
        for i, targets in enumerate(order):
            intersection = (1 << size) - 1
            for label in emitted:
                if (label >> i) & 1:
                    intersection &= label
            equal(intersection, targets, order, i, r)
        if r >= size:
            # With the gate removed an excursion via one extra point reaches all.
            full = (1 << (r + 1)) - 1
            equal(closure(padded(order, r, gate=False)), (full,) * (r + 1))
    return count


def main() -> None:
    """Enumerate all labelled diagrams and count the first misses."""
    counts = []
    total = 0
    for m in range(LAST + 1):
        cases = [recover(order) for order in orders(m)]
        counts.append(len(cases))
        total += sum(cases)
    equal(counts, [1, 2, 7, 45, 500])
    print("Preorders by number of positive indices", *counts)
    print("First misses over three consecutive levels", total)


if __name__ == "__main__":
    main()
