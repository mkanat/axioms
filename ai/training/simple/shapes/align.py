"""Observe a change between two aligned Collections, preserving both positions."""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.rows import double, singleton

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.shapes.rows import Rows, Words

BEFORE = 3
AFTER = 5
SINGLE = 5
FLANK = 2


class Move(NamedTuple):
    """Replace source positions [first, stop) and keep the two outer Collections."""

    first: int
    stop: int
    insert: Words

    def apply(self, text: Words) -> Words:
        """Reject a move with missing or overlapping flanks."""
        if not 0 <= self.first <= self.stop <= len(text):
            raise ValueError(f"Invalid interval {self}")
        return (*text[: self.first], *self.insert, *text[self.stop :])

    def width(self) -> int:
        """Count removed positions."""
        return self.stop - self.first

    def inverse(self, text: Words) -> Move:
        """Compute an exact inverse in the same question, even when the widths differ."""
        return Move(
            self.first, self.first + len(self.insert), text[self.first : self.stop]
        )


class Alignment(NamedTuple):
    """Positions in the single unit and the double unit and agreements outside them."""

    i: int
    j: int
    u: int
    v: int
    left: int
    right: int

    def order(self) -> tuple[int, int, int]:
        """Prefer the most shared positions, then the weaker side, then less change."""
        return (
            self.left + self.right,
            min(self.left, self.right),
            self.i + self.u - self.j - self.v,
        )

    def exchange(self, one: Words, two: Words, *, split: bool) -> Move:
        """Read the same agreement in either direction."""
        if split:
            return Move(self.i, self.j, two[self.u : self.v])
        return Move(self.u, self.v, one[self.i : self.j])

    def complete(self, one: Words, two: Words) -> bool:
        """Check whether both flanks agree all the way to the ends."""
        return (
            self.left == self.i == self.u
            and self.right == len(one) - self.j == len(two) - self.v
        )


class Observation(NamedTuple):
    """An occurrence in one page. The field simple identifies the single-unit side."""

    page: int
    simple: bool
    a: int
    b: int
    one: Words
    two: Words
    alignment: Alignment
    ties: int


def flanks(
    one: Words, two: Words, intervals: tuple[int, int, int, int]
) -> tuple[int, int]:
    """Extend the exact left and right agreements separately."""
    i, j, u, v = intervals
    left = right = 0
    while left < min(i, u) and one[i - left - 1] == two[u - left - 1]:
        left += 1
    while (
        j + right < len(one)
        and v + right < len(two)
        and one[j + right] == two[v + right]
    ):
        right += 1
    return left, right


def pairs(text: Words) -> dict[Words, list[int]]:
    """List the positions of each ordered pair containing a word."""
    index: dict[Words, list[int]] = {}
    for i in range(len(text) - 1):
        if text[i].isalpha() or text[i + 1].isalpha():
            index.setdefault(text[i : i + 2], []).append(i)
    return index


def choose(
    one: Words, two: Words, m: int, index: dict[Words, list[int]] | None = None
) -> tuple[Alignment, ...]:
    """Find the strongest sharing around an interval containing the mark at m."""
    sites = pairs(one) if index is None else index
    left = [
        (offset + FLANK, u)
        for u in range(max(FLANK, m - BEFORE), m + 1)
        for offset in sites.get(two[u - FLANK : u], ())
    ]
    if not left:
        return ()
    right = [
        (offset, v)
        for v in range(m + 1, min(m + AFTER + 1, len(two) - FLANK) + 1)
        for offset in sites.get(two[v : v + FLANK], ())
    ]
    kept: list[Alignment] = []
    for i, u in left:
        for j, v in right:
            if not i <= j <= i + SINGLE:
                continue
            # If an edge of a nonempty edit is identical, it belongs to the
            # surrounding agreement. The trimmed interval is tested separately.
            if i < j and (one[i] == two[u] or one[j - 1] == two[v - 1]):
                continue
            current = Alignment(i, j, u, v, *flanks(one, two, (i, j, u, v)))
            if kept and current.order() > kept[0].order():
                kept.clear()
            if not kept or current.order() == kept[0].order():
                kept.append(current)
    return tuple(sorted(kept))


def align_page(
    page: int, singles: Rows, doubles: Rows, end: str, *, simple: bool
) -> Iterator[Observation]:
    """Compare complete single units against all adjacent pairs from the other row."""
    tested = [
        (b, (*x, end, *y), len(x))
        for b, (x, y) in enumerate(itertools.pairwise(doubles))
        if double(x, y)
    ]
    if not tested:
        return
    for a, one in enumerate(singles):
        if not singleton(one):
            continue
        index = pairs(one)
        for b, two, m in tested:
            results = choose(one, two, m, index)
            if results:
                yield Observation(
                    page, simple, a, b, one, two, results[0], len(results)
                )
