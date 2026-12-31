"""Compare a signed column with the other positions available in the same rows."""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import pairwise
from math import lcm
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import END, START

if TYPE_CHECKING:
    from .data import Edge, Rows


@cache
def part(word: str, side: int) -> str:
    """Positive widths read the beginning. Negative widths read the end."""
    if not side or word in {START, END}:
        return word
    signs = pieces(word)
    return "".join(signs[:side] if side > 0 else signs[side:])


def sign(n: int) -> int:
    """Return a ternary comparison."""
    return (n > 0) - (n < 0)


class Column:
    """Count the immediate relationship and its within-line rearrangements."""

    def __init__(
        self,
        rows: Rows,
        width: int,
        distance: int = 1,
        *,
        right_width: int | None = None,
    ) -> None:
        """Use integer arithmetic even for fractional permutation expectations."""
        self.width = width
        self.right_width = width if right_width is None else right_width
        self.distance = distance
        self.seen: Counter[Edge] = Counter()
        self.expected: Counter[Edge] = Counter()
        self.together: Counter[Edge] = Counter()
        self.unit = lcm(*(n * max(n - 1, 1) for n in set(map(len, rows))))
        for row in rows:
            n = len(row)
            left = [part(w, -width) for w in row]
            right = [part(w, self.right_width) for w in row]
            if distance == 1:
                self.seen[(START, right[0])] += 1
                self.seen[(left[-1], END)] += 1
                self.expected.update(
                    {(START, w): m * self.unit // n for w, m in Counter(right).items()}
                )
                self.expected.update(
                    {(w, END): m * self.unit // n for w, m in Counter(left).items()}
                )
            if n <= distance:
                continue
            weight = self.unit * (n - distance) // (n * (n - 1))
            self.seen.update(zip(left[:-distance], right[distance:], strict=True))
            for i, x in enumerate(left):
                for j, y in enumerate(right):
                    if i != j:
                        self.expected[(x, y)] += weight
                        self.together[(x, y)] += 1

    def key(self, x: str, y: str) -> Edge:
        """Read both sides of a requested relation."""
        return part(x, -self.width), part(y, self.right_width)

    def vote(self, x: str, y: str) -> int:
        """Return the direction of the excess in training."""
        edge = self.key(x, y)
        return sign(self.seen[edge] * self.unit - self.expected[edge])

    def present(self, x: str, y: str) -> int:
        """One vote for any placement, however often repeated."""
        return int(self.key(x, y) in self.seen)


class Roles:
    """Read a boundary by its outer signs at two resolutions and its whole words."""

    def __init__(self, rows: Rows) -> None:
        """Group observed Masses, keeping the two directions distinct."""
        self.one = Column(rows, 1)
        self.two = Column(rows, 2)
        self.direct = {p for r in rows for p in pairwise((START, *r, END))}

    def contributions(self, x: str, y: str) -> tuple[int, int, int, int]:
        """Evidence excluding absolute positions."""
        return (
            int((x, y) in self.direct),
            self.two.present(x, y),
            self.one.vote(x, y),
            self.two.vote(x, y),
        )
