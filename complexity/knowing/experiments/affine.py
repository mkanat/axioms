"""Construct binary linear maps by counting collisions on explicit lists.

Integers encode bit strings, low position first. No SAT questions occur here.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

type Group = tuple[int, ...]
type Matrix = tuple[int, ...]


def label(columns: Sequence[int], x: int) -> int:
    """XOR the selected columns. Further bits of x are ignored."""
    z = 0
    for i, v in enumerate(columns):
        if x >> i & 1:
            z ^= v
    return z


def greedy(n: int, r: int, groups: Sequence[Group]) -> Matrix:
    """Charge each pair once, at its highest differing bit."""
    if n < 0 or r < 0:
        raise ValueError("Negative dimension")
    by_last: list[Counter[int]] = [Counter() for _ in range(n)]
    for group in groups:
        if len(set(group)) != len(group) or any(not 0 <= x < 1 << n for x in group):
            raise ValueError("Expected distinct n-bit strings within each group")
        for x, y in combinations(group, 2):
            diff = x ^ y
            by_last[diff.bit_length() - 1][diff] += 1
    columns: list[int] = []
    for pairs in by_last:
        avoid: Counter[int] = Counter()
        for diff, cost in pairs.items():
            avoid[label(columns, diff)] += cost
        columns.append(min(range(1 << r), key=avoid.__getitem__))
    return tuple(columns)


@dataclass(frozen=True)
class Fiber:
    """Represent a full-rank affine restriction by a small pivot table."""

    columns: Matrix
    target: int
    pivots: int
    table: tuple[int, ...]

    @classmethod
    def build(cls, columns: Matrix, r: int, target: int) -> Fiber:
        """Record the unique pivot vector for each right-hand side."""
        if not 0 <= target < 1 << r or any(not 0 <= c < 1 << r for c in columns):
            raise ValueError("Out-of-range label")
        table = {0: 0}
        pivots = 0
        for i, c in enumerate(columns):
            if c not in table:
                pivots |= 1 << i
                table.update({x ^ c: y | (1 << i) for x, y in table.items()})
        if len(table) != 1 << r:
            raise ValueError("The proposed matrix has deficient rank")
        return cls(columns, target, pivots, tuple(table[z] for z in range(1 << r)))

    @property
    def rank(self) -> int:
        """Number of forced positions."""
        return self.pivots.bit_count()

    def free(self, k: int) -> list[int]:
        """Include all positions beyond the printed prefix."""
        if k < len(self.columns):
            raise ValueError("Input too short for this fiber")
        return [i for i in range(k) if not (self.pivots >> i & 1)]

    def generate(self, k: int, x: int) -> int:
        """Lift k-r bits to k bits in this fiber."""
        if not 0 <= x < 1 << (k - self.rank):
            raise ValueError("Out-of-range free bits")
        y = sum((x >> i & 1) << j for i, j in enumerate(self.free(k)))
        return y | self.table[self.target ^ label(self.columns, y)]

    def coefficients(self, k: int) -> tuple[int, ...]:
        """Column expansion of the affine output, followed by its constant."""
        return (
            *(1 << i | self.table[label(self.columns, 1 << i)] for i in self.free(k)),
            self.table[self.target],
        )


def cover(n: int, r: int, groups: Iterable[Group]) -> tuple[Fiber, ...]:
    """Keep selecting fibers until every group has at least one hit."""
    todo = tuple(sorted(set(groups)))
    if any(len(g) != 1 << r for g in todo):
        raise ValueError("Wrong group size")
    out = []
    while todo:
        c = greedy(n, r, todo)
        images = [{label(c, x) for x in group} for group in todo]
        votes = Counter(z for image in images for z in image)
        t = max(range(1 << r), key=votes.__getitem__)
        if 2 * votes[t] <= len(todo):
            raise ArithmeticError("Expected a strict majority")
        out.append(Fiber.build(c, r, t))
        todo = tuple(g for g, s in zip(todo, images, strict=True) if t not in s)
    return tuple(out)
