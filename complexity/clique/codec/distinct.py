"""Intervals for distinct walk labels after the repeated labels are known.

A mask records which of the first k-1 columns increase rank on these
vertices. These columns and the last one use the parity equations. A
dependent column is just a combination of the basis columns seen so far.
All arithmetic is integral, also when the mask interval itself is shorter
than one permutation block.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import comb, factorial
from typing import TYPE_CHECKING

from .digits import Digit, bitset, ones, require, restore, subset
from .matrix import Basis
from .palette import full, tag
from .walks import _suffix

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .walks import Classes

type Labels = tuple[int, ...]


def _masks(z: int, k: int) -> Iterator[tuple[int, int]]:
    """Count all headers of a given final rank, including their free columns."""
    for r in range(min(z, k), 0, -1):
        exponent = r * (k - r + z) - comb(r + 1, 2)
        yield r, comb(k - 1, r - 1) << exponent


def _limit(z: int, k: int) -> int:
    q = 1 << k
    if not z or not k or z > q:
        return comb(q, z)
    width = sum(size for _, size in _masks(z, k))
    # With at most half the ordered tuples lost to collisions, the tree
    # sometimes wins before we need the exact large binomial coefficient.
    tree = width // factorial(z)
    if z * (z - 1) <= q and width << 1 <= 1 << (z * k):
        return tree
    return min(comb(q, z), tree)


# The same pair recurs at many sizes and early stops. Bound the bit length
# of individual cached results as well as the number of entries.
_CACHE_BITS = 1 << 16
_cached_limit = lru_cache(maxsize=57344)(_limit)


def limit(z: int, k: int) -> int:
    """Bound usable sets, taking the cheaper of a subset rank and the tree."""
    return _cached_limit(z, k) if z * k <= _CACHE_BITS else _limit(z, k)


@dataclass(frozen=True, slots=True)
class Schedule:
    """Store each combination as a mask on the original column numbers."""

    dependent: dict[int, int]
    start: int
    size: int


def _inspect(labels: Labels, k: int) -> Digit:
    basis = Basis()
    basis.insert((1 << len(labels)) - 1)
    positions = []
    coefficients = []
    for i in range(k - 1):
        vector = bitset(v for v, c in enumerate(labels) if c >> i & 1)
        if basis.insert(vector):
            positions.append(i)
        else:
            coefficients.append(basis.solve(vector))
    r = len(positions) + 1
    offset = sum(amount for p, amount in _masks(len(labels), k) if p > r)
    header = subset(k - 1, positions).value
    for a in coefficients:
        header = (header << r) | a
    size = full(len(labels), r)
    return Digit(offset + header * size, sum(s for _, s in _masks(len(labels), k)))


def _schedule(z: int, k: int, point: int) -> Schedule:
    offset = 0
    for rank, amount in _masks(z, k):
        if point < offset + amount:
            r = rank
            break
        offset += amount
    else:
        raise ValueError("Outside rank mask range")
    size = full(z, r)
    code = (point - offset) // size
    positions = restore(k - 1, r - 1, code >> (r * (k - r)))
    free = {i + 1 for i in positions}
    dep: dict[int, int] = {}
    order = [0]
    for j in range(1, k):
        if j in free:
            order.append(j)
        else:
            shift = r * (k - r - len(dep) - 1)
            bits = (code >> shift) % (1 << r)
            require(bits < 1 << len(order), "Nonzero padding in basis coefficients")
            dep[j] = bitset(order[i] for i in ones(bits))
    return Schedule(dep, offset + code * size, size)


def _advance(classes: Classes, splits: Classes, flag: int) -> Classes:
    low = {c: m - splits[c] for c, m in classes.items() if splits[c] < m}
    return low | {c + flag: z for c, z in splits.items() if z}


def target(fixed: Labels, j: int) -> int:
    """Move the known rows of the homogeneous walk equations to the right."""
    rhs = 0
    for c in fixed:
        if c >> (j - 1) & 1:
            rhs ^= tag(c, j)
    return rhs


@dataclass
class Span:
    """Ranges in the labeled table with all earlier multiplicities included."""

    start: int
    width: int
    copies: int = 1
    rows: Classes | None = None

    def split(
        self,
        classes: Classes,
        request: Labels | int,
        flag: int,
        rhs: int,
        remaining: int,
    ) -> Classes:
        """Read one column of choices, ranked by class split sizes."""
        counts = (
            Counter(c % (2 * flag) for c in request)
            if isinstance(request, tuple)
            else Counter[int]()
        )
        suffix = _suffix(classes, self.rows)
        splits: Classes = {}
        stop = self.start + self.width
        for c, m in classes.items():
            later = suffix.pop()
            row = 2 * c + 1 if self.rows is None else self.rows[c]
            for count in range(m + 1):
                residual = rhs ^ (row if count % 2 else 0)
                ways, _ = later.measure(residual)
                mult = self.copies * comb(m, count)
                width = ways * remaining * mult
                match = (
                    count == counts[c + flag]
                    if isinstance(request, tuple)
                    else request < self.start + width
                )
                if match:
                    require(width > 0 and self.start + width <= stop, "Invalid split")
                    self.width = width
                    self.copies = mult
                    splits[c] = count
                    rhs = residual
                    break
                self.start += width
            else:
                raise ValueError("No split matches the requested position")
        return _advance(classes, splits, flag)


def interval(
    z: int,
    k: int,
    schedule: Schedule,
    fixed: Labels,
    request: Labels | int,
) -> tuple[Span, Labels]:
    """Follow the same splits from an observed histogram or an integer."""
    span = Span(schedule.start, schedule.size)
    classes = {0: z}
    future = schedule.size
    rank = 1
    for j in range(1, k + 1):
        flag = 1 << (j - 1)
        if j in schedule.dependent:
            mask = schedule.dependent[j]
            splits = {
                c: (m if (mask & (2 * c + 1)).bit_count() % 2 else 0)
                for c, m in classes.items()
            }
            classes = _advance(classes, splits, flag)
        else:
            future >>= z - rank
            classes = span.split(classes, request, flag, target(fixed, j), future)
            rank += 1
    require(future == 1 and span.width == span.copies, "Invalid label interval")
    result = tuple(c for c, m in classes.items() for _ in range(m))
    require(isinstance(request, int) or result == request, "Incorrect label order")
    return span, result


def encode(labels: Labels, k: int, fixed: Labels) -> Digit:
    """Compress strictly increasing labels with known contributions to parity."""
    z = len(labels)
    size = limit(z, k)
    if size == comb(1 << k, z):
        return subset(1 << k, labels)
    schedule = _schedule(z, k, _inspect(labels, k).value)
    span, _ = interval(z, k, schedule, fixed, labels)
    unit = factorial(z)
    require(span.width == unit, "Expected distinct labels")
    return Digit(span.start // unit, size)


def decode(z: int, k: int, fixed: Labels, rank: int) -> Labels:
    """Choose the last integer of the indicated permutation block."""
    size = limit(z, k)
    require(0 <= rank < size, "Invalid distinct set rank")
    if size == comb(1 << k, z):
        return restore(1 << k, z, rank)
    unit = factorial(z)
    point = (rank + 1) * unit - 1
    schedule = _schedule(z, k, point)
    span, labels = interval(z, k, schedule, fixed, point)
    require(span.width == unit and span.start // unit == rank, "Unused set rank")
    return labels
