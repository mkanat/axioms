"""Choose independent input columns from the partially distinguished vertices."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .codec import validate
from .digits import bitset, ones, require
from .matrix import Basis, mirror, unpack, upper

if TYPE_CHECKING:
    from .distinct import Labels
    from .palette import Graph

type Rows = dict[int, int]


def advance(rows: Rows, labels: set[int], j: int) -> Rows | None:
    """Prefer the last answer, then the first independent class indicator."""
    flag = 1 << (j - 1)
    classes = sorted(labels)
    old = [rows[c % flag] for c in classes]
    basis = Basis()
    for b in range(j):
        require(
            basis.insert(bitset(i for i, r in enumerate(old) if r >> b & 1)),
            "Dependent probes",
        )
    newest = bitset(i for i, c in enumerate(classes) if c & flag)
    if not basis.reduce(newest)[0]:
        if len(classes) == j:
            return None
        newest = next(1 << i for i in range(len(classes)) if basis.reduce(1 << i)[0])
    return {c: old[i] | (((newest >> i) & 1) << j) for i, c in enumerate(classes)}


def trace(graph: Graph, k: int) -> tuple[Labels, int]:
    """Report both the labels and the number of independent probes used."""
    n = len(graph)
    labels = [0] * n
    rows = {0: 1}
    for j in range(1, k + 1):
        flag = 1 << (j - 1)
        query = bitset(v for v, c in enumerate(labels) if rows[c] & flag)
        for v, row in enumerate(graph):
            if (row & query).bit_count() % 2:
                labels[v] |= flag
        if j == k:
            return tuple(labels), j
        extra = advance(rows, set(labels), j)
        if extra is None:
            return tuple(labels), j
        rows = extra
    raise ValueError("No probes requested")


def inputs(labels: Labels, k: int) -> Labels:
    """Reconstruct the probe rows from labels with no adjacency information."""
    rows = {0: 1}
    for j in range(1, k):
        mask = (1 << j) - 1
        update = advance(rows, {c & mask for c in labels}, j)
        if update is None:
            raise ValueError("Not enough occupied classes")
        rows = update
    mask = (1 << (k - 1)) - 1
    return tuple(rows[c & mask] for c in labels)


def order(rows: Labels, k: int) -> tuple[int, ...]:
    """Move a basis of vertex rows to the front, preserving other positions."""
    basis = Basis()
    pivots = []
    rest = []
    for i, row in enumerate(rows):
        if basis.insert(row):
            pivots.append(i)
        else:
            rest.append(i)
    require(len(pivots) == k, "Insufficient pivot rank")
    return (*pivots, *rest)


def complete(labels: Labels, rows: Labels, k: int, free: int) -> Graph:
    """With the pivots first, impose every prescribed answer column."""
    n = len(labels)
    basis = Basis()
    for row in rows[:k]:
        require(basis.insert(row), "Pivots must come first")
    entries = mirror(unpack(free, upper(n - k)))
    out = [0] * k + [x << k for x in entries]
    for i in (*range(k, n), *range(k)):
        target = labels[i]
        for neighbor in ones(out[i]):
            target ^= rows[neighbor]
        coeff = basis.solve(target)
        out[i] |= coeff
        if i >= k:
            for p in ones(coeff):
                out[p] |= 1 << i
    result = tuple(out)
    validate(result)
    return result
