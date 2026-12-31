"""Independently enumerate exchanged intervals by their defining properties."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise, product
from typing import TYPE_CHECKING

from ai.training.revisions.movement.data import Observation, Pieces

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.movement.data import Pair, Words

type Block = tuple[int, int, int]


def runs(old: Words, new: Words) -> set[Block]:
    """Enumerate every intact segment with a distinctive shared position."""
    here = Counter(old)
    there = Counter(new)
    common = {
        w
        for w in old
        if here[w] == there[w] == 1 and any(c.isascii() and c.isalnum() for c in w)
    }
    result = set()
    for a, b in product(range(len(old)), range(len(new))):
        if old[a] != new[b] or (a and b and old[a - 1] == new[b - 1]):
            continue
        for w in range(1, min(len(old) - a, len(new) - b) + 1):
            if old[a : a + w] != new[b : b + w]:
                break
            if a + w < len(old) and b + w < len(new) and old[a + w] == new[b + w]:
                continue
            if common.intersection(old[a : a + w]):
                result.add((a, b, w))
    return result


def reverse(old: Words, new: Words) -> Pieces | None:
    """Keep a unique maximum crossing, rejecting ambiguous explanations."""
    choices = []
    for (x, b, w), (y, a, v) in product(runs(old, new), repeat=2):
        if x + w > y or a + v > b:
            continue
        parts = Pieces(
            old[:x],
            old[x : x + w],
            old[x + w : y],
            old[y : y + v],
            old[y + v :],
            new[:a],
            new[a + v : b],
            new[b + w :],
        )
        if parts.new != new:
            raise ValueError("Mismatched movement")
        choices.append((w + v, parts))
    if not choices:
        return None
    best = max(c for c, _ in choices)
    if max(len(old), len(new)) > best + 8:
        return None
    matches = [e for c, e in choices if c == best]
    return matches[0] if len(matches) == 1 else None


def anchors(row: Words) -> dict[Words, int]:
    """Attach Start to the first pair and End to the last."""
    columns = [("", *row[:1]), *pairwise(row), (*row[-1:], "")]
    counts = Counter(columns)
    return {c: i - 1 for i, c in enumerate(columns) if counts[c] == 1}


def discover(pair: Pair) -> Iterator[Observation]:
    """Find the shortest admissible intervals before resolving overlaps."""
    a, b = pair.old, pair.new
    if min(len(a), len(b)) < 2 or max(len(a), len(b)) > 4096:
        return
    c, d = anchors(a), anchors(b)
    shared = {(i, d[key]) for key, i in c.items() if key in d}
    starts = {(0, 0)} | {
        (i + 2, j + 2) for i, j in shared if i + 2 < len(a) and j + 2 < len(b)
    }
    stops = {(len(a), len(b))} | {(i, j) for i, j in shared if i > 0 and j > 0}
    options = []
    for (i, j), (z, q) in product(starts, stops):
        if (
            min(z - i, q - j) < 2
            or max(z - i, q - j) > 28
            or a[i] == b[j]
            or a[z - 1] == b[q - 1]
        ):
            continue
        parts = reverse(a[i:z], b[j:q])
        if parts:
            options.append((z - i + q - j, i, j, z, q, parts))
    used_old: set[int] = set()
    used_new: set[int] = set()
    chosen = []
    for _, i, j, z, q, parts in sorted(options):
        if used_old.intersection(range(i, z)) or used_new.intersection(range(j, q)):
            continue
        used_old.update(range(i, z))
        used_new.update(range(j, q))
        chosen.append(
            Observation(pair.ref, i, j, a[max(0, i - 5) : i], a[z : z + 5], parts)
        )
    yield from sorted(chosen)
