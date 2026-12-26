"""Exact joint degree tails in an affine family of alternating matrices.

Pack the binary vector equation AR = T in blocks of k bits, one per vertex.
Only edges touching a tested vertex and the free entries in the last answer
need to pass through the degree counters. Eliminate the other edges first.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import comb
from typing import TYPE_CHECKING

from .digits import ones, require
from .matrix import Basis

if TYPE_CHECKING:
    from collections.abc import Iterator

type Column = tuple[int, int]
type Cuts = dict[int, int]


def _residue(space: Basis, vector: int) -> int:
    """Reduce even the bits below a missing pivot, to get a linear projection."""
    kept = 0
    while vector:
        rest, _ = space.reduce(vector)
        if not rest:
            break
        bit = 1 << (rest.bit_length() - 1)
        kept |= bit
        vector = rest ^ bit
    return kept


def _suffix(columns: list[Column]) -> list[Basis]:
    tail = Basis()
    spans = []
    for vector, _ in reversed(columns):
        spans.append(tail)
        if tail.reduce(vector)[0]:
            new = Basis()
            new.pivots = tail.pivots.copy()
            new.insert(vector)
            tail = new
    spans.reverse()
    return spans


def _count(columns: list[Column], target: int, start: int, overflow: int) -> int:
    states = Counter({(target, start): 1})
    for (vector, step), tail in zip(columns, _suffix(columns), strict=True):
        new: Counter[tuple[int, int]] = Counter()
        both = not tail.reduce(vector)[0]
        for (rhs, used), count in states.items():
            if both or not tail.reduce(rhs)[0]:
                new[(rhs, used)] += count
            if not ((used + step) & overflow) and (
                both or not tail.reduce(rhs ^ vector)[0]
            ):
                new[(rhs ^ vector, used + step)] += count
        states = new
    return states.total() if columns or not target else 0


@dataclass(frozen=True)
class System:
    """A query matrix and its answer, with some final bits left open."""

    rows: tuple[int, ...]
    answers: tuple[int, ...]
    k: int
    free: int = 0

    @property
    def n(self) -> int:
        """Number of active vertices."""
        return len(self.rows)

    def _edge(self, i: int, j: int) -> int:
        return (self.rows[i] << (self.k * j)) | (self.rows[j] << (self.k * i))

    def _toggle(self, i: int) -> int:
        return 1 << (self.k * (i + 1) - 1)

    def _columns(self, ticks: Cuts, rest: list[int]) -> Iterator[Column]:
        for i, j in combinations(ticks, 2):
            yield self._edge(i, j), ticks[i] + ticks[j]
        for i in ticks:
            if self.free >> i & 1:
                yield self._toggle(i), 0
        for j in rest:
            for i, step in ticks.items():
                yield self._edge(i, j), step
            if self.free >> j & 1:
                yield self._toggle(j), 0

    def _target(self) -> int:
        return sum(row << (self.k * i) for i, row in enumerate(self.answers))

    def unrestricted(self) -> int:
        """Count every completion, including choices for the open answer bits."""
        space = Basis()
        for i, j in combinations(range(self.n), 2):
            space.insert(self._edge(i, j))
        for i in ones(self.free):
            space.insert(self._toggle(i))
        if space.reduce(self._target())[0]:
            return 0
        return 1 << (comb(self.n, 2) + self.free.bit_count() - len(space.pivots))

    def count(self, cuts: Cuts) -> int:
        """Count completions with degree strictly below each indicated cutoff."""
        require(all(0 <= i < self.n for i in cuts), "Invalid degree test")
        if any(d <= 0 for d in cuts.values()):
            return 0
        caps = {i: d for i, d in cuts.items() if d < self.n}
        if not caps:
            return self.unrestricted()
        # Initialize each field so reaching the forbidden degree sets the guard bit.
        guard = 1 << self.n.bit_length()
        ticks = {i: (2 * guard) ** r for r, i in enumerate(caps)}
        start = sum((guard - d) * ticks[i] for i, d in caps.items())
        rest = [j for j in range(self.n) if j not in caps]
        space = Basis()
        for i, j in combinations(rest, 2):
            space.insert(self._edge(i, j))
        exponent = comb(len(rest), 2) - len(space.pivots)
        target = _residue(space, self._target())
        columns = [
            (_residue(space, vector), cost)
            for vector, cost in self._columns(ticks, rest)
        ]
        return _count(columns, target, start, guard * sum(ticks.values())) << exponent
