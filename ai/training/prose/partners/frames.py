"""Locate shared signed columns by grouping observations around each origin."""

from __future__ import annotations

from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.literal.audit import Words


class Row(NamedTuple):
    """One observation with the nearer Mass listed first on each side."""

    left: Words
    right: Words


type Frames = dict[tuple[int, int, int, int], set[int]]


def frames(rows: list[Row], *, flip: bool = False) -> Frames:
    """Group witnesses by both occupied positions instead of matching row pairs."""
    result: Frames = {}
    for i, r in enumerate(rows):
        a, b = (r.right, r.left) if flip else r
        for j, left in enumerate(a):
            for k, right in enumerate(b):
                result.setdefault((j, left, k, right), set()).add(i)
    return result


def supported(a: Frames, b: Frames) -> tuple[bool, bool]:
    """Check for any match and for two distinct observations per spelling."""
    shared = a.keys() & b.keys()
    twice = all(len(set(chain.from_iterable(d[k] for k in shared))) > 1 for d in (a, b))
    return bool(shared), twice
