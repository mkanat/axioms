"""Count compatible graphs fixed by permutations moving at most four vertices."""

from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from itertools import combinations
from math import comb
from typing import TYPE_CHECKING

from .digits import bitset
from .matrix import Basis

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .joint_degrees import System
    from .matrix import Edge

PAIR = 2
TRIPLE = 3
LIMIT = 4
type Block = tuple[int, ...]
type Cycles = tuple[Block, ...]


def permutations(n: int) -> int:
    """Count permutations of support at most four, including the identity."""
    return 1 + comb(n, 2) + 2 * comb(n, 3) + 9 * comb(n, 4)


def root(n: int) -> int:
    """Sum 2 to the number of edge orbits over the allowed cycle types."""
    m = comb(n, 2)
    total = 1 << m
    if n >= PAIR:
        total += comb(n, 2) << (m - n + 2)
    if n >= TRIPLE:
        total += 2 * comb(n, 3) << (m - 2 * n + 4)
    if n >= LIMIT:
        total += 3 * comb(n, 4) << (m - 2 * n + 6)
        total += 6 * comb(n, 4) << (m - 3 * n + 8)
    return total


def classes(test: System) -> Cycles:
    """Keep assigned and open portions of the current table separate."""
    groups: defaultdict[tuple[int, int], list[int]] = defaultdict(list)
    for i, value in enumerate(test.answers):
        groups[(value, test.free >> i & 1)].append(i)
    return tuple(tuple(part) for part in groups.values() if len(part) > 1)


def types(groups: Cycles) -> Iterator[tuple[Cycles, int]]:
    """Group the permutations by conjugacy inside each partial class."""
    for group in groups:
        n = len(group)
        yield (group[:2],), comb(n, 2)
        if n >= TRIPLE:
            yield (group[:3],), 2 * comb(n, 3)
        if n >= LIMIT:
            yield (group[:4],), 6 * comb(n, 4)
            yield (group[:2], group[2:4]), 3 * comb(n, 4)
    for a, b in combinations(groups, 2):
        yield (a[:2], b[:2]), comb(len(a), 2) * comb(len(b), 2)


def _partner(i: int, j: int) -> Edge:
    return (i, j) if i < j else (j, i)


class Equations:
    """One binary variable per edge and one equation per prescribed answer bit."""

    def __init__(self, test: System) -> None:
        """Ignore exactly the open entries in the newest column."""
        self.size = test.k * test.n
        self.edges = list(combinations(range(test.n), 2))
        skip = bitset(test.k * (i + 1) - 1 for i in range(test.n) if test.free >> i & 1)
        self.rhs = sum(x << (test.k * i) for i, x in enumerate(test.answers)) & ~skip
        self.coeff = {
            (i, j): ((test.rows[i] << (test.k * j)) | (test.rows[j] << (test.k * i)))
            & ~skip
            for i, j in self.edges
        }

    @cached_property
    def unrestricted(self) -> int:
        """Count of all compatible graphs before imposing symmetries."""
        return self.fixed(())

    def fixed(self, cycles: Cycles) -> int:
        """Identify edge variables around each orbit before elimination."""
        action = {
            i: group[(j + 1) % len(group)]
            for group in cycles
            for j, i in enumerate(group)
        }
        seen: set[Edge] = set()
        basis = Basis()
        nullity = 0
        for first in self.edges:
            edge = first
            if edge in seen:
                continue
            column = 0
            while edge not in seen:
                i, j = edge
                seen.add(edge)
                column ^= self.coeff[edge]
                edge = _partner(action.get(i, i), action.get(j, j))
            nullity += int(not basis.insert(column))
        return 0 if basis.reduce(self.rhs)[0] else 1 << nullity


def mass(test: System) -> int:
    """Compute the additive fixed-point sum at a partial class split."""
    system = Equations(test)
    if not system.unrestricted:
        return 0
    return system.unrestricted + sum(
        count * system.fixed(cycles) for cycles, count in types(classes(test))
    )
