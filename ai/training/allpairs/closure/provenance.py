"""Recover one inclusion-minimal fresh proof down to signed occurrence shifts."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.closure.run import pair

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.closure.run import Pair, Rows


class Step(NamedTuple):
    """Two zero-based occurrence anchors and the common shift to the targets."""

    row1: int
    column1: int
    row2: int
    column2: int
    shift: int


def supports(table: list[set[Pair]], goal: Pair) -> Iterator[int]:
    """Enumerate all inclusion-minimal sets of supporting row IDs."""
    for mask, known in enumerate(table):
        if goal in known and all(
            goal not in table[mask ^ bit]
            for bit in (1 << k for k in range(mask.bit_length()))
            if bit & mask
        ):
            yield mask


def proof(rows: Rows, table: list[set[Pair]], goal: Pair, mask: int) -> list[Step]:
    """Replay a minimal mask using genuine positions, preserving arrow direction."""
    if mask == 0 and goal in table[0]:
        return []
    for i, j in combinations([k for k in range(len(rows)) if mask & (1 << k)], 2):
        rest = mask ^ (1 << i) ^ (1 << j)
        for a, x in enumerate(rows[i]):
            for b, y in enumerate(rows[j]):
                if pair(x, y) != goal:
                    continue
                for d in range(-min(a, b), min(len(rows[i]) - a, len(rows[j]) - b)):
                    origin = pair(rows[i][a + d], rows[j][b + d])
                    if origin in table[rest]:
                        return [
                            *proof(rows, table, origin, rest),
                            Step(i, a + d, j, b + d, -d),
                        ]
    raise ValueError("Missing proof. Supply a minimal support from the same rows.")
