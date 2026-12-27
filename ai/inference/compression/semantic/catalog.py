"""Keep only consecutive judgments for one anchor, or exhibit a contradiction."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence


class CycleError(ValueError):
    """Three observed judgments contradict Transitivity."""

    def __init__(self, a: int, b: int, c: int):
        """Record the actual choices a over b, b over c and c over a."""
        self.items = (a, b, c)
        super().__init__(f"{a} > {b} > {c} > {a}")


def retain(items: int, answers: Sequence[bool]) -> bytes:
    """Read winners in combinations(range(items), 2) order. True favors the lower ID."""
    if not 2 <= items <= 256:
        raise ValueError("Expected distinct one-byte item IDs starting at zero")
    wins: set[tuple[int, int]] = set()
    for (a, b), first in zip(combinations(range(items), 2), answers, strict=True):
        if not isinstance(first, bool):
            raise TypeError("Expected a winner for every pair")
        wins.add((a, b) if first else (b, a))

    # Insert before the first item beaten. Each neighbor is then a direct
    # judgment, even if a longer path will turn out to contradict the model.
    chain: list[int] = []
    for item in range(items):
        i = next((i for i, x in enumerate(chain) if (item, x) in wins), len(chain))
        chain.insert(i, item)

    # For each start, extend by one premise at a time. At the first conflict
    # a > b was already checked, b > c is adjacent and c > a was observed.
    for i, a in enumerate(chain):
        for j in range(i + 2, items):
            b, c = chain[j - 1], chain[j]
            if (c, a) in wins:
                raise CycleError(a, b, c)
    return bytes(chain)


def proof(chain: bytes, left: int, right: int) -> bytes:
    """Return a path from winner to loser. Each consecutive pair is a premise."""
    if left == right:
        raise ValueError("Expected two different items")
    start, end = sorted((chain.index(left), chain.index(right)))
    return chain[start : end + 1]
