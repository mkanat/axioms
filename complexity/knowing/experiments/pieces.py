"""Count the effects of imposing one test per sign pair on selected cells."""

from __future__ import annotations

from functools import cache
from itertools import combinations
from typing import TYPE_CHECKING

from .matching import solutions

if TYPE_CHECKING:
    from collections.abc import Iterator


def partial(n: int, cells: int) -> Iterator[int]:
    """List the partial matchings in row order, without visiting nonmatchings."""

    def visit(row: int, free: int, selected: int) -> Iterator[int]:
        if row == n:
            yield selected
            return
        yield from visit(row + 1, free, selected)
        possible = (cells >> (row * n)) & free
        while possible:
            bit = possible & -possible
            possible -= bit
            yield from visit(row + 1, free ^ bit, selected | (bit << (row * n)))

    yield from visit(0, (1 << n) - 1, 0)


def synchronized(patterns: tuple[int, ...]) -> bool:
    """Necessary within a 3 by 3 block. Two distinct permutations differ on one cycle."""
    for first, second in combinations(patterns, 2):
        changed = first ^ second
        if any((third ^ first) & changed not in {0, changed} for third in patterns):
            return False
    return True


def cover_cost(patterns: tuple[int, ...]) -> int:
    """Minimum number of groups passing the simultaneous crossing test."""

    @cache
    def cost(unseen: int) -> int:
        if not unseen:
            return 0
        first = unseen & -unseen
        return 1 + min(
            cost(unseen ^ group)
            for group in groups
            if group & first and group & unseen == group
        )

    groups = tuple(
        group
        for group in range(1, 1 << len(patterns))
        if synchronized(tuple(p for i, p in enumerate(patterns) if group >> i & 1))
    )
    return cost((1 << len(patterns)) - 1)


def square() -> dict[int, int]:
    """Every choice of constrained cells in a three by three square."""
    n = 3
    full = (1 << (n * n)) - 1
    perms = tuple(p & full for p in solutions(n))
    counts: dict[int, int] = {}
    for cells in range(full + 1):
        patterns = tuple(sorted({p & cells for p in perms}))
        matchings = tuple(partial(n, cells))
        if len(matchings) != len(set(matchings)) or set(matchings) != {
            x & cells for p in perms for x in range(full + 1) if x & p == x
        }:
            raise ArithmeticError(f"Partial matching error on {cells}")
        q = cover_cost(patterns)
        r = max(p.bit_count() for p in matchings)
        if not (
            len(matchings) <= q * 3**r
            and 5 ** (r // 3) <= q * 2 ** (r // 3)
            and len(matchings) <= 9 * q**5
            and q == (len(patterns) + 1) // 2
            and (q == 1) == (cells.bit_count() <= 1)
        ):
            raise ArithmeticError(f"Bound failed on {cells}")
        counts[q] = counts.get(q, 0) + 1
    return counts
