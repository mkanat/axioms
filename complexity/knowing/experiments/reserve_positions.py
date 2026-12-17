"""Serve whole bundles online and check the residual Hall condition on small boards."""

from __future__ import annotations

from collections import deque
from itertools import combinations
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterable

type Rows = dict[int, frozenset[int]]


def augment(rows: Rows, root: int, blocked: set[int], owner: dict[int, int]) -> None:
    """Find a shortest path to one more position for a request."""
    queue = deque([root])
    back: dict[int, tuple[int, int]] = {}
    while queue:
        x = queue.popleft()
        for y in sorted(rows[x] - blocked):
            if y not in owner:
                owner[y] = x
                while x != root:
                    x, edge = back[x]
                    owner[edge] = x
                return
            z = owner[y]
            if z != root and z not in back:
                back[z] = x, y
                queue.append(z)
    raise ArithmeticError("No augmenting path")


class Registry:
    """Use a literal scan for heavy words here. The field decoder has its own test."""

    def __init__(self, rows: Rows, demand: int, threshold: int) -> None:
        """Leave all positions free."""
        self.rows = rows
        self.demand = demand
        self.threshold = threshold
        self.bundles: Rows = {}
        self.watched: set[int] = set()
        self.owner: dict[int, int] = {}
        self.peak = 0

    def blocked(self) -> set[int]:
        """Combine positions occupied by a bundle with all idle inspections."""
        return self.watched | self.owner.keys()

    def plan(self, extra: Iterable[int]) -> dict[int, int]:
        """Close after the tentative block and match before the block."""
        blocked = self.blocked()
        seen = blocked.union(extra)
        batch: list[int] = []
        again = self.rows.keys() - self.bundles.keys()
        while again:
            heavy = [
                x for x in sorted(again) if len(self.rows[x] & seen) >= self.threshold
            ]
            if not heavy:
                break
            for x in heavy:
                seen.update(self.rows[x])
            batch.extend(heavy)
            again.difference_update(heavy)
        self.peak = max(self.peak, len(batch))
        owner: dict[int, int] = {}
        for x in batch:
            for _ in range(self.demand):
                augment(self.rows, x, blocked, owner)
        return owner

    def commit(self, x: int, proposal: dict[int, int]) -> None:
        """Reserve one request only. All the other proposed matches are temporary."""
        p = frozenset(y for y, a in proposal.items() if a == x)
        equal(len(p), self.demand)
        require(x not in self.bundles and p <= self.rows[x] - self.blocked())
        self.bundles[x] = p
        self.owner.update(dict.fromkeys(p, x))

    def serve(self, x: int) -> None:
        """Get a particular word's bundle."""
        if x not in self.bundles:
            self.commit(x, self.plan(self.rows[x]))

    def inspect(self, y: int) -> int | None:
        """Declare a position idle, recognize its owner or commit a new owner."""
        if y not in self.blocked():
            proposal = self.plan([y])
            if y in proposal:
                self.commit(proposal[y], proposal)
        self.watched.add(y)
        return self.owner.get(y)

    def trim(self, watched: set[int], keep: set[int]) -> None:
        """Drop inspections and bundles outside the retained support."""
        require(watched <= self.watched)
        require(keep <= self.bundles.keys())
        require(all(y not in self.owner or self.owner[y] in keep for y in watched))
        self.watched = watched.copy()
        for x in self.bundles.keys() - keep:
            for y in self.bundles.pop(x):
                equal(self.owner.pop(y), x)

    def validate(self, k: int) -> None:
        """Check the invariant by enumeration, without using the matching algorithm."""
        equal(len(self.owner), self.demand * len(self.bundles))
        for x, p in self.bundles.items():
            equal(len(p), self.demand)
            require(p <= self.rows[x])
            require(all(self.owner[y] == x for y in p))
        free = self.rows.keys() - self.bundles.keys()
        for size in range(1, min(len(free), k) + 1):
            for group in combinations(free, size):
                image = set[int]().union(*(self.rows[x] for x in group))
                require(len(image - self.blocked()) >= size * self.demand)
