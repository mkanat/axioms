"""Count and rank arbitrary walk histograms using the singleton vertices."""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import accumulate, pairwise
from math import comb
from typing import TYPE_CHECKING

from . import distinct
from .digits import Digit, require, restore, subset

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .distinct import Labels


def repeat_counts(n: int, q: int) -> list[int]:
    """Coefficients of (1 + x²/(1-x))**q through degree n."""
    counts = [1, 0, q]
    for d in range(3, n + 1):
        num = 2 * (d - 1) * counts[-1] + 2 * (q - d + 2) * counts[-2]
        num += (d - 3 - q) * counts[-3]
        counts.append(num // d)
    return counts[: n + 1]


def _parts(q: int, d: int) -> Iterator[tuple[int, int]]:
    for t in range(1, min(q, d // 2) + 1):
        yield t, comb(q, t) * comb(d - t - 1, t - 1)


def _repeats(q: int, fixed: Labels) -> Digit:
    """Rank the subset of repeated colors, then their ordered multiplicities."""
    d = len(fixed)
    if not d:
        return Digit(0, 1)
    amounts = Counter(fixed)
    t = len(amounts)
    offset = sum(size for j, size in _parts(q, d) if j < t)
    cuts = [a - 1 for a in accumulate(v - 1 for v in amounts.values())]
    choice = subset(q, tuple(amounts)).then(subset(d - t - 1, cuts[:-1]))
    return Digit(offset + choice.value, repeat_counts(d, q)[-1])


def _restore(q: int, d: int, value: int) -> Labels:
    if not d:
        return ()
    for t, size in _parts(q, d):
        if value < size:
            a, b = divmod(value, comb(d - t - 1, t - 1))
            colors = restore(q, t, a)
            bounds = (-1, *restore(d - t - 1, t - 1, b), d - t - 1)
            lengths = [right - left + 1 for left, right in pairwise(bounds)]
            return tuple(
                c for c, m in zip(colors, lengths, strict=True) for _ in range(m)
            )
        value -= size
    raise ValueError("Invalid repeated labels")


def _sizes(n: int, k: int) -> Iterator[tuple[int, int]]:
    for d, repeats in enumerate(repeat_counts(n, 1 << k)):
        if repeats:
            yield d, repeats * distinct.limit(n - d, k)


@lru_cache(maxsize=512)
def count(n: int, k: int) -> int:
    """Allocate a single integer range over all multiplicities."""
    return sum(size for _, size in _sizes(n, k))


def encode(labels: Labels, k: int) -> Digit:
    """Encode a sorted sequence with ties, with no loss of multiplicities."""
    n = len(labels)
    counts = Counter(labels)
    fixed = tuple(c for c in labels if counts[c] > 1)
    single = tuple(c for c in labels if counts[c] == 1)
    value = _repeats(1 << k, fixed).then(distinct.encode(single, k, fixed))
    offset = sum(size for d, size in _sizes(n, k) if d < len(fixed))
    return Digit(offset + value.value, count(n, k))


def decode(n: int, k: int, value: int) -> Labels:
    """Reconstruct the repeated labels first, then the singleton ones."""
    for d, size in _sizes(n, k):
        if value < size:
            a, b = divmod(value, distinct.limit(n - d, k))
            fixed = _restore(1 << k, d, a)
            single = distinct.decode(n - d, k, fixed, b)
            require(set(fixed).isdisjoint(single), "Repeated singleton label")
            return tuple(sorted(fixed + single))
        value -= size
    raise ValueError("Outside histogram range")
