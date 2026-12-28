"""Certify individual FP16 coefficients forced by token judgments.

All coordinates use units of 2**-24. Only the search for certificates uses
approximation. Every bound on a missing coefficient is checked with integers.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from itertools import product
from typing import TYPE_CHECKING

import numpy as np
from numpy import asarray, asfortranarray, concatenate, int64
from numpy import sum as array_sum

if TYPE_CHECKING:
    from numpy.typing import NDArray

type Ints = NDArray[int64]
type Bounds = list[tuple[int, int]]
_LIMIT = (1 << 63) - 1


def _levels() -> tuple[int, ...]:
    """Enumerate every distinct finite binary16 number in the chosen units."""
    positive = list(range(1, 1024))
    for exponent in range(1, 31):
        positive.extend(
            significand << (exponent - 1) for significand in range(1024, 2048)
        )
    return tuple([-x for x in reversed(positive)] + [0] + positive)


LEVELS = _levels()


def _size(x: Ints) -> int:
    """Bound magnitudes as Python integers, including the most negative int64."""
    if x.dtype != int64 or not x.size:
        raise ValueError("Expected nonempty signed 64-bit integers")
    return max(abs(int(x.min())), abs(int(x.max())))


def _check(bound: int) -> None:
    if bound > _LIMIT:
        raise OverflowError("Integer certificate would exceed int64")


def comparisons(near: Ints, far: Ints) -> tuple[Ints, Ints]:
    """Expand d(x,near) < d(x,far) as A x <= b, using integrality."""
    if near.shape != far.shape or near.ndim != 2:
        raise ValueError("One pair of known reference vectors per judgment")
    maximum = max(_size(near), _size(far))
    _check(4 * maximum)
    _check(2 * near.shape[1] * maximum**2 + 1)
    matrix = 2 * (far - near)
    rhs = array_sum(far * far, axis=1) - array_sum(near * near, axis=1) - 1
    return matrix, rhs


def slack(matrix: Ints, rhs: Ints, center: Ints) -> Ints:
    """Translate an integer system from x to x - center."""
    _check(_size(rhs) + matrix.shape[1] * _size(matrix) * _size(center))
    return rhs - matrix @ center


def _combine(matrix: Ints, residual: Ints, weights: Ints) -> tuple[Ints, Ints]:
    """Form only nonnegative integer combinations of the observed inequalities."""
    if weights.ndim != 2 or weights.shape != (2 * matrix.shape[1], len(matrix)):
        raise ValueError("Expected positive and negative witnesses for every unknown")
    factor = len(matrix) * _size(weights)
    if int(weights.min()) < 0:
        raise ValueError("A negative multiplier can reverse a premise")
    _check(factor * _size(matrix))
    _check(factor * _size(residual))
    return weights @ asfortranarray(matrix), weights @ residual


def bounds(matrix: Ints, rhs: Ints, center: Ints, weights: Ints) -> Bounds | None:
    """Return necessary intervals, or None if the proposal proves too little."""
    v, b = _combine(matrix, slack(matrix, rhs, center), weights)
    # Each row is a verified inequality v . (x-center) <= b.
    n = matrix.shape[1]
    _check(n * _size(v))
    diagonal = concatenate((v[:n].diagonal(), -v[n:].diagonal()))
    if int(diagonal.min()) <= 0:
        return None
    off = array_sum(np.abs(v), axis=1) - diagonal
    if (diagonal <= off).any():
        return None
    # Whichever coordinate maximizes |x_i-center_i| has a row of its sign.
    # That row implies (diagonal - off) * radius <= b. Round down exactly.
    radius = int((b // (diagonal - off)).max())
    if radius < 0:
        raise ValueError("No feasible row")
    # Use Python integers now, since the product can exceed the input range.
    limit = [
        (int(t) + int(o) * radius) // int(d)
        for t, o, d in zip(b, off, diagonal, strict=True)
    ]
    return [
        (int(center[i]) - limit[i + n], int(center[i]) + limit[i]) for i in range(n)
    ]


def forced(intervals: Bounds) -> dict[int, int]:
    """Keep only intervals with a single possible binary16 value."""
    found = {}
    for i, (low, high) in enumerate(intervals):
        first = bisect_left(LEVELS, low)
        stop = bisect_right(LEVELS, high)
        if first >= stop:
            raise ValueError("An interval contains no finite binary16 value")
        if first + 1 == stop:
            found[i] = LEVELS[first]
    return found


def finish(matrix: Ints, rhs: Ints, intervals: Bounds) -> dict[int, int]:
    """Check the joint implications when a small box still has several candidates."""
    ranges = []
    count = 1
    for low, high in intervals:
        left = bisect_left(LEVELS, low)
        right = bisect_right(LEVELS, high)
        count *= right - left
        if count > 1024:
            return {}
        ranges.append(LEVELS[left:right])
    feasible = [
        row
        for row in product(*ranges)
        if int(slack(matrix, rhs, asarray(row, dtype=int64)).min()) >= 0
    ]
    if not feasible:
        raise ValueError("No feasible binary16 row")
    return {
        i: values[0]
        for i, values in enumerate(zip(*feasible, strict=True))
        if len(set(values)) == 1
    }
