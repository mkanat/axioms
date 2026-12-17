"""Rank color histograms when probes adapt to the answers already observed."""

from __future__ import annotations

from collections import Counter
from math import comb, factorial
from typing import TYPE_CHECKING

from . import distinct, histogram, probe_masks, probes
from .digits import Digit, require, restore, subset
from .distinct import _advance
from .histogram import _repeats, _restore
from .palette import full

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .distinct import Labels, Schedule, Span
    from .probes import Rows


def _sizes(n: int, k: int) -> Iterator[tuple[int, int]]:
    """Use the full-rank mask alone if the whole set is distinct."""
    yield 0, full(n, k) // factorial(n)
    for d, c in enumerate(histogram.repeat_counts(n, 1 << k)):
        if d and c:
            yield d, c * probe_masks.limit(n - d, k)


def count(n: int, k: int) -> int:
    """Count the allocated intervals for completed tables."""
    return sum(x for _, x in _sizes(n, k))


def _target(rows: Rows, classes: Rows, flag: int, fixed: Labels) -> int:
    """Compute alternation with the new input, subtracting every known output."""
    total = 0
    for c, m in classes.items():
        if m % 2 and rows[c] & flag:
            total ^= c
    for label in fixed:
        c = label % flag
        if rows[c] & flag:
            total ^= c
        if label & flag:
            total ^= rows[c]
    return total


def _interval(
    z: int, k: int, schedule: Schedule, fixed: Labels, request: Labels | int
) -> tuple[Span, Labels]:
    span = distinct.Span(schedule.start, schedule.size)
    rows = {0: 1}
    classes = {0: z}
    future = schedule.size
    rank = 1
    for j in range(1, k + 1):
        flag = 1 << (j - 1)
        if j in schedule.dependent:
            mask = schedule.dependent[j]
            splits = {
                c: (m if (mask & rows[c]).bit_count() % 2 else 0)
                for c, m in classes.items()
            }
            classes = _advance(classes, splits, flag)
        else:
            span.rows = rows
            future >>= z - rank
            rhs = _target(rows, classes, flag, fixed)
            classes = span.split(classes, request, flag, rhs, future)
            rank += 1
        if j < k:
            occupied = set(classes) | {c % (2 * flag) for c in fixed}
            more = probes.advance(rows, occupied, j)
            if more is None:
                raise ValueError("The indicated profile stopped earlier")
            rows = more
    require(len(classes) == z and span.width == factorial(z), "Invalid singleton width")
    result = tuple(classes)
    require(isinstance(request, int) or result == request, "Inconsistent order")
    return span, result


def _single(single: Labels, k: int, fixed: Labels) -> Digit:
    z = len(single)
    unit = factorial(z)
    if fixed:
        size = probe_masks.limit(z, k)
        if size == comb(1 << k, z):
            return subset(1 << k, single)
        rows = probes.inputs(single + fixed, k)
        header = probe_masks.encode(single, k, rows[:z])
        schedule = probe_masks.decode(z, k, header)
    else:
        size = full(z, k) // unit
        schedule = distinct.Schedule({}, 0, full(z, k))
    span, _ = _interval(z, k, schedule, fixed, single)
    return Digit(span.start // unit, size)


def _recover(z: int, k: int, fixed: Labels, index: int) -> Labels:
    point = (index + 1) * factorial(z) - 1
    if fixed:
        if probe_masks.limit(z, k) == comb(1 << k, z):
            return restore(1 << k, z, index)
        schedule = probe_masks.decode(z, k, point)
    else:
        schedule = distinct.Schedule({}, 0, full(z, k))
    span, labels = _interval(z, k, schedule, fixed, point)
    require(span.start // factorial(z) == index, "Unused rank")
    return labels


def encode(labels: Labels, k: int) -> int:
    """Send repeated labels first and adapt using both parts of the histogram."""
    counts = Counter(labels)
    fixed = tuple(c for c in labels if counts[c] > 1)
    single = tuple(c for c in labels if counts[c] == 1)
    header = _repeats(1 << k, fixed)
    code = header.then(_single(single, k, fixed))
    offset = 0
    for d, size in _sizes(len(labels), k):
        if d == len(fixed):
            require(code.size == size, "Mismatched singleton range")
            return offset + code.value
        offset += size
    raise ValueError("Missing repeated-label range")


def decode(n: int, k: int, value: int) -> Labels:
    """Undo the adaptive splits and return all labels in increasing order."""
    for d, size in _sizes(n, k):
        if value < size:
            if not d:
                return _recover(n, k, (), value)
            a, b = divmod(value, probe_masks.limit(n - d, k))
            fixed = _restore(1 << k, d, a)
            return tuple(sorted(fixed + _recover(n - d, k, fixed, b)))
        value -= size
    raise ValueError("Outside histogram range")
