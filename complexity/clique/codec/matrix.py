"""Permute a simple graph and solve its linear parity constraints."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, starmap
from math import comb
from typing import TYPE_CHECKING

from .digits import Digit, bitset, join, ones, require, split
from .palette import BLOCKS, tag

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from .palette import Graph

type Edge = tuple[int, int]


def permute(graph: Graph, order: tuple[int, ...]) -> Graph:
    """Relabel the vertices so that order[i] is now vertex i."""
    reverse = [0] * len(graph)
    for new, old in enumerate(order):
        reverse[old] = new
    return tuple(bitset(reverse[i] for i in ones(graph[old])) for old in order)


def mirror(half: list[int]) -> list[int]:
    """Fill in symmetric copies for a set of unordered pairs."""
    rows = half.copy()
    for x, mask in enumerate(half):
        for y in ones(mask):
            rows[y] |= 1 << x
    return rows


def upper(n: int) -> tuple[int, ...]:
    """Make row masks for the strict upper triangle."""
    return tuple((1 << n) - (2 << i) for i in range(n))


def _runs(mask: int) -> Iterator[tuple[int, int]]:
    while mask:
        low = mask & -mask
        above = (mask + low) & ~mask
        pos = low.bit_length() - 1
        width = above.bit_length() - 1 - pos
        yield pos, width
        mask ^= above - low


def _take(row: int, mask: int) -> Digit:
    value = count = 0
    for pos, width in _runs(mask):
        value |= ((row >> pos) % (1 << width)) << count
        count += width
    return Digit(value, 1 << count)


def _put(code: int, mask: int) -> int:
    row = 0
    for pos, width in _runs(mask):
        row |= (code % (1 << width)) << pos
        code >>= width
    return row


def bits(graph: Graph, masks: tuple[int, ...]) -> Digit:
    """Pack the selected row positions in order."""
    return join(starmap(_take, zip(graph, masks, strict=True)))


def unpack(code: int, masks: tuple[int, ...]) -> list[int]:
    """Unpack the selected positions without reflecting the edges yet."""
    values = split(code, [1 << mask.bit_count() for mask in masks])
    return list(starmap(_put, zip(values, masks, strict=True)))


class Basis:
    """Do column elimination over binary vectors with coefficient recovery."""

    def __init__(self) -> None:
        """Start with the zero subspace."""
        self.pivots: dict[int, tuple[int, int]] = {}

    def reduce(self, vector: int) -> tuple[int, int]:
        """Return the residue and the basis coefficients already used."""
        code = 0
        while vector:
            p = self.pivots.get(vector.bit_length())
            if p is None:
                break
            vector ^= p[0]
            code ^= p[1]
        return vector, code

    def insert(self, vector: int) -> bool:
        """Insert exactly when the rank increases."""
        x, c = self.reduce(vector)
        if not x:
            return False
        self.pivots[x.bit_length()] = (x, c ^ (1 << len(self.pivots)))
        return True

    def solve(self, vector: int) -> int:
        """Represent the vector on the original independent columns."""
        remainder, code = self.reduce(vector)
        require(remainder == 0, "Inconsistent parity equations")
        return code


def independent(
    indices: Iterable[int], labels: tuple[int, ...], k: int
) -> tuple[tuple[int, ...], Basis]:
    """Take a basis of prefix vectors among the indicated vertices."""
    basis = Basis()
    result = []
    for i in indices:
        if basis.insert(tag(labels[i], k)):
            result.append(i)
            if len(result) == k:
                break
    require(len(result) == k, "Prefix vectors do not span the color space")
    return tuple(result), basis


def regions(labels: tuple[int, ...], k: int) -> tuple[int, ...]:
    """Partition the occupied colors into five spanning parts, balanced by count."""
    available = set(labels)
    owners = [0] * (1 << k)
    vector = tuple(range(1 << k))
    for r in range(BLOCKS):
        picked, _ = independent(sorted(available), vector, k)
        for c in picked:
            owners[c] = r
            available.remove(c)
    for i, c in enumerate(sorted(available)):
        owners[c] = i % BLOCKS
    return tuple(owners)


def residual(rows: list[int], labels: tuple[int, ...], k: int, idx: int) -> int:
    """Read one row of V + AU without constructing a dense linear system."""
    out = labels[idx]
    for other in ones(rows[idx]):
        out ^= tag(labels[other], k)
    return out


@dataclass
class Frame:
    """Independent missing edge positions for all alternating equations."""

    labels: tuple[int, ...]
    k: int
    owners: tuple[int, ...]
    local: list[tuple[tuple[int, ...], Basis]]
    special: tuple[int, ...]
    basis: Basis
    edges: list[Edge]
    masks: tuple[int, ...]

    def finish(self, half: list[int]) -> Graph:
        """Recover local parity bits and solve the residual system on 5k vertices."""
        rows = mirror(half)
        special = set(self.special)
        for i, label in enumerate(self.labels):
            if i in special:
                continue
            reps, system = self.local[self.owners[label]]
            choice = system.solve(residual(rows, self.labels, self.k, i))
            for j in ones(choice):
                rows[i] |= 1 << reps[j]
                rows[reps[j]] |= 1 << i
        rhs = sum(
            residual(rows, self.labels, self.k, v) << (j * self.k)
            for j, v in enumerate(self.special)
        )
        for e in ones(self.basis.solve(rhs)):
            x, y = self.edges[e]
            rows[x] |= 1 << y
            rows[y] |= 1 << x
        return tuple(rows)


def _special(
    labels: tuple[int, ...], k: int, reps: tuple[int, ...], owners: tuple[int, ...]
) -> tuple[Basis, list[Edge]]:
    small = Basis()
    chosen = []
    for i, j in combinations(range(len(reps)), 2):
        x, y = reps[i], reps[j]
        if (owners[labels[x]] - owners[labels[y]]) % BLOCKS in {1, BLOCKS - 1}:
            continue
        column = (tag(labels[x], k) << (j * k)) | (tag(labels[y], k) << (i * k))
        if small.insert(column):
            chosen.append((x, y))
    require(
        len(chosen) == len(reps) * k - comb(k + 1, 2),
        "Insufficient rank on block representatives",
    )
    return small, chosen


def frame(labels: tuple[int, ...], k: int) -> Frame:
    """Reserve parity positions and leave all adjacent block pairs available."""
    owners = regions(labels, k)
    vertices = [
        [i for i, t in enumerate(labels) if owners[t] == j] for j in range(BLOCKS)
    ]
    local = [independent(part, labels, k) for part in vertices]
    reps = tuple(i for chosen, _ in local for i in chosen)
    special = set(reps)
    system, chosen = _special(labels, k, reps, owners)
    groups = [bitset(part) for part in vertices]
    masks = list(upper(len(labels)))
    for i, t in enumerate(labels):
        group = owners[t]
        masks[i] &= ~(groups[group - 1] | groups[(group + 1) % BLOCKS])
        if i not in special:
            for j in local[group][0]:
                masks[min(i, j)] &= ~(1 << max(i, j))
    for x, y in chosen:
        masks[min(x, y)] &= ~(1 << max(x, y))
    return Frame(labels, k, owners, local, reps, system, chosen, tuple(masks))
