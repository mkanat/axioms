"""Enclose every ratio in projection_test.md with integer and rational arithmetic.

The one- and two-projection cases require different bounds. At fixed scale
the early ratio increases with the number of projections, so three suffices
for all larger integers. No measured masses or waveforms enter this check.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from fractions import Fraction
from functools import cache
from itertools import pairwise

# The index i represents u = i/GRID. Table entries are floors of y^3.
GRID = 600_000
STABLE = GRID // 6
CUBE = 10**18
TABLE = [CUBE * i**3 // (GRID**2 * (GRID - 3 * i)) for i in range(STABLE + 1)]
HEIGHT = 10**10
WEIGHT = 10**13
DEN = 10**9
MAX_SECONDS = 78
START = GRID * 16 // 1000
SPLIT = GRID * 29 // 1000
STOP = GRID // 20
type Bounds = tuple[int, int]


def root_floor(n: int, power: int) -> int:
    """Compute the greatest integer with the given power at most n."""
    left = 0
    right = 1 << ((n.bit_length() + power - 1) // power)
    while right - left > 1:
        mid = (left + right) // 2
        if mid**power <= n:
            left = mid
        else:
            right = mid
    return left


def check_domain() -> None:
    """Verify the stable upper endpoint and the first-duration lower bound."""
    low = Fraction(START, GRID)
    high = Fraction(STOP, GRID)
    y_bound = Fraction(16265, 10**6)
    sqrt_bound = Fraction(12754, 100000)
    numerator = Fraction(997, 1000)
    octave = Fraction(6349, 1000)
    # N = Z - yZ' decreases with u. All projection factors in H are >= 1.
    if not (
        high**3 / (1 - 3 * high) * 64 > Fraction(1, 108)
        and low**3 / (1 - 3 * low) < y_bound**3
        and y_bound < sqrt_bound**2
        and numerator**3 * (1 - 2 * low) ** 3 * (1 - 3 * low) ** 4 < (1 - 6 * low) ** 3
        and octave**3 < 2**8
    ):
        raise ArithmeticError("Failed to bracket the domain")
    duration = (
        Fraction(5, 96 * 50)
        * Fraction(7, 22)
        * 4
        * numerator
        / (y_bound**2 * sqrt_bound)
        * Fraction(3, 8)
        * (octave - 1)
    )
    if duration <= MAX_SECONDS:
        raise ArithmeticError("Small scales are still in play")
    print(f"For u at 50 Hz no bigger than 0.016, D1 exceeds {float(duration):.4f} s")


def height_floor(left: int, right: int, m: int) -> int:
    """Floor of an upper bound for scaled H. Exact floor for a single point."""
    # H^6 = (1-6u)^6 (1-2u)^(3m-6)/(1-3u)^(8+3m).
    num = (GRID - 6 * left) ** 6 * GRID**8 * HEIGHT**6
    den = (GRID - 3 * right) ** (8 + 3 * m)
    if m == 1:
        den *= (GRID - 2 * right) ** 3
    else:
        num *= (GRID - 2 * left) ** (3 * m - 6)
    return root_floor(num // den, 6)


@cache
def height(i: int, m: int) -> int:
    """Evaluate at a grid point, rounding down."""
    return height_floor(i, i, m)


@cache
def peak(m: int) -> tuple[int, int, int]:
    """Locate the only maximum using the sign of the log derivative."""
    left, right = 0, STABLE
    while right - left > 1:
        mid = (left + right) // 2
        if m * GRID * (GRID - 6 * mid) - 40 * GRID * mid + 96 * mid**2 > 0:
            left = mid
        else:
            right = mid
    return left, right, height_floor(left, right, m) + 1


def height_range(left: int, right: int, m: int) -> Bounds:
    """Enclose H on a whole interval, including a possible interior peak."""
    a, b = height(left, m), height(right, m)
    start, end, maximum = peak(m)
    upper = maximum if left < end and right > start else max(a, b) + 1
    return min(a, b), upper


def partition(pieces: int) -> tuple[list[int], list[int], list[Bounds]]:
    """Partition x = (f / first frequency)^(1/3) up to the cube root of two."""
    end = root_floor(2 * DEN**3, 3)
    knots = [DEN + (end - DEN) * i // pieces for i in range(pieces + 1)]
    # Integrating x^-9 leaves differences of x^-8 and a common factor.
    inv = [WEIGHT * DEN**8 // x**8 for x in knots]
    weights = [(a - b - 1, a - b + 1) for a, b in pairwise(inv)]
    weights[-1] = (weights[-1][0], inv[-2] - WEIGHT * DEN**8 // (end + 1) ** 8 + 1)
    if any(lo <= 0 for lo, _ in weights):
        raise ArithmeticError("Nonpositive lower weight")
    sixth = [x**6 for x in knots]
    sixth[-1] = (end + 1) ** 6
    return sixth[:-1], sixth[1:], weights


def cube(i: int, octave: int, x6: int) -> int:
    """Floor of the scaled y cubed at one corner. The octave starts at 25 times octave Hz."""
    return CUBE * i**3 * octave**2 * x6 // (GRID**2 * (GRID - 3 * i) * 4 * DEN**6)


def ratios(
    start: int,
    stop: int,
    first: int,
    orders: tuple[int, ...],
    boxes: tuple[list[int], list[int], list[Bounds]],
) -> dict[int, tuple[Fraction, Fraction]]:
    """Enclose the two weighted integrals and divide in opposite directions."""
    left, right, weights = boxes
    totals: dict[tuple[int, int], Bounds] = {}
    for octave in (first, 2 * first):
        # Include all ties between rounded-down cubes. At the stability limit
        # the last grid point has H = 0. Only stable subintervals are needed.
        low = [max(0, bisect_left(TABLE, cube(start, octave, v)) - 1) for v in left]
        high = [min(STABLE, bisect_right(TABLE, cube(stop, octave, v))) for v in right]
        for m in orders:
            lo, hi = 0, 0
            for a, b, (w1, w2) in zip(low, high, weights, strict=True):
                lower, upper = height_range(a, b, m)
                lo += lower * w1
                hi += upper * w2
            totals[(octave, m)] = lo, hi
    result: dict[int, tuple[Fraction, Fraction]] = {}
    for m in orders:
        lo, hi = totals[(first, m)]
        later_low, later_high = totals[(2 * first, m)]
        result[m] = Fraction(later_low, hi), Fraction(later_high, lo)
    return result


def check(pieces: int, step: int) -> None:
    """Check rational bounds for every box before printing rounded diagnostics."""
    if (SPLIT - START) % step or (STOP - SPLIT) % step:
        raise ValueError("Scale boxes must meet at the split")
    boxes = partition(pieces)
    one, two_low, two_high, three = Fraction(0), Fraction(2), Fraction(0), Fraction(2)
    for i in range(START, STOP, step):
        early = ratios(i, i + step, 1, (1, 2, 3), boxes)
        one = max(one, early[1][1])
        three = min(three, early[3][0])
        if i < SPLIT:
            two_low = min(two_low, early[2][0])
        else:
            late = ratios(i, i + step, 4, (2,), boxes)
            two_high = max(two_high, late[2][1])
    if not (
        one < Fraction(10013, 10000)
        and two_low > Fraction(10049, 10000)
        and two_high < Fraction(96, 100)
        and three > Fraction(10066, 10000)
    ):
        raise ArithmeticError("Insufficient separation")
    print(f"{pieces} frequency pieces, {(STOP - START) // step} scale intervals")
    print(
        "In table order", *(f"{float(x):.8f}" for x in (one, two_low, two_high, three))
    )


if __name__ == "__main__":
    check_domain()
    check(256, 60)
    check(512, 30)
