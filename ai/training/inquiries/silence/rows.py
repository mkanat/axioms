"""Place a question word relative to two other question words in the passage."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt


type Positions = set[int]


class Columns(NamedTuple):
    """Proposals from each side, and the intersection of their displacements."""

    left: Positions
    right: Positions
    common: Positions


class Variants(NamedTuple):
    """Checks on direction, alignment and continuity."""

    bag: bool
    adjacent: Positions
    without_one: Positions
    mirror: Positions
    unsigned: Positions


def intersection(left: Positions, right: Positions) -> bool:
    """Require distinct occurrences when no signs are kept."""
    return bool(left and right and (len(left) > 1 or left != right))


class Rows:
    """Lookup passage positions by Mass for one prompt, preserving all occurrences."""

    def __init__(self, prompt: Prompt) -> None:
        """Build an occurrence table without adding boundary tokens."""
        self.p = fold(prompt.passage)
        self.q = fold(prompt.question)
        self.n = len(self.p)
        self.at: dict[str, Positions] = defaultdict(set)
        for k, w in enumerate(self.p):
            self.at[w].add(k)
        self.empty: Positions = set()

    def positions(self, x: str) -> Positions:
        """Yield all observed sites of x."""
        return self.at.get(x, self.empty)

    def sides(self, i: int, first: int = 1, last: int = 3, sign: int = 1) -> Columns:
        """Put a center k where a neighbor d away at i+d lands at k + sign*d."""
        left: Positions = set()
        right: Positions = set()
        for h in range(first, last + 1):
            d = sign * h
            if i >= h:
                for p in self.positions(self.q[i - h]):
                    k = p + d
                    if 0 <= k < self.n:
                        left.add(k)
            if i + h < len(self.q):
                for p in self.positions(self.q[i + h]):
                    k = p - d
                    if 0 <= k < self.n:
                        right.add(k)
        return Columns(left, right, left & right)

    def variants(self, i: int) -> Variants:
        """Erase positions or signs without reusing a passage token as both anchors."""
        left: set[int] = set()
        right: set[int] = set()
        first: dict[int, Positions] = defaultdict(set)
        second: dict[int, Positions] = defaultdict(set)
        for d in (-3, -2, -1, 1, 2, 3):
            if 0 <= i + d < len(self.q):
                sites = self.positions(self.q[i + d])
                (left if d < 0 else right).update(sites)
                turns = first if d < 0 else second
                for j in sites:
                    for k in (j + d, j - d):
                        if 0 <= k < self.n:
                            turns[k].add(j)
        both = {
            k for k in first.keys() & second.keys() if intersection(first[k], second[k])
        }
        return Variants(
            intersection(left, right),
            self.sides(i, 1, 1).common,
            self.sides(i, 2).common,
            self.sides(i, sign=-1).common,
            both,
        )
