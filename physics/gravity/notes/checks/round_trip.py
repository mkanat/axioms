"""Check the frozen-circle return calculation and its timing consequences.

Only the long-orbit limit is used for the timing integrals. No empirical
strength of gravity is needed. Run from anywhere with Python 3.10 or newer.
"""

from __future__ import annotations

from math import ceil, fsum, pi, sin, sqrt
from math import pow as real_power

FIRST = 76.9640929  # first measured doubling in GW170817
EQUAL = 0.25
F0 = 50
STABLE = 1 / 6
ROOT_TOLERANCE = 1e-13
RATIO_TOLERANCE = 1e-8
RATIO_CEILINGS = (1.00262, 0.99553, 0.97524)
DURATION_FLOOR = 79
H0_FLOOR = 0.997
Y_LOWER = 0.01
Y_UPPER = 0.21


def require(message: str, *, condition: bool) -> None:
    """Check even if run with Python optimizations enabled."""
    if not condition:
        raise ArithmeticError(message)


def check_sum() -> None:
    """For M = 1 compare the exact infinite sum with a bounded finite sum."""
    for omega in (0.3, 0.02, 0.001):
        limit = ceil(200 / omega)
        partial = fsum((2 * sin(2 * omega * j) / j) ** 2 for j in range(1, limit + 1))
        total = 4 * pi * omega - 8 * omega**2
        require("Unbounded tail", condition=0 <= total - partial <= 4 / limit)
        print(f"{omega=:g}, {partial=:.8f}, {total=:.8f}, tail <= {4 / limit:.8f}")


def y(u: float) -> float:
    """Convert the relative inverse radius to the frequency variable."""
    return u / real_power(1 - 3 * u, 1 / 3)


def inverse(scale: float) -> float:
    """Solve for u using u^3 + (3u-1)y^3 = 0."""
    u = scale
    for _ in range(7):
        u -= (u**3 + (3 * u - 1) * scale**3) / (3 * u**2 + 3 * scale**3)
    require(
        "Bad inverse", condition=0 < u <= STABLE and abs(y(u) - scale) < ROOT_TOLERANCE
    )
    return u


def factor(scale: float, *, short: bool, legs: int = 2) -> float:
    """Return the factor multiplying the leading time per frequency."""
    lag = 2 * legs * pi * real_power(scale, 1.5)
    if short:
        return 1 + 3 * scale - lag
    u = inverse(scale)
    return (1 - 6 * u) / ((1 - 2 * u) * real_power(1 - 3 * u, 7 / 3) * (1 + lag))


def duration(
    start: float, scale: float, pieces: int, *, short: bool, legs: int = 2
) -> float:
    """Duration for equal counts with Simpson integration, scale measured at 50 Hz."""
    step = start / F0 / pieces

    def integrand(q: float) -> float:
        return real_power(q, -11 / 3) * factor(
            scale * real_power(q, 2 / 3), short=short, legs=legs
        )

    integral = fsum(
        integrand((pieces + j) * step)
        * (1 if j in {0, pieces} else 2 if j % 2 == 0 else 4)
        for j in range(pieces + 1)
    )
    return 5 / (96 * pi * F0 * EQUAL * real_power(scale, 2.5)) * (step / 3) * integral


def check_scale() -> None:
    """Endpoint arithmetic for the monotonicity proof."""
    u = 0.016
    h0 = (1 - 6 * u) / ((1 - 2 * u) * (1 - 3 * u) ** (4 / 3))
    require("Low frequency factor", condition=h0 > H0_FLOOR)
    floor = 5 / (96 * pi * F0 * EQUAL * u**2.5) * 3 / 8 * (2 ** (8 / 3) - 1)
    floor *= H0_FLOOR / (1 + 4 * pi * u**1.5)
    require("Short duration", condition=floor > DURATION_FLOOR)
    print(f"For Y <= 0.016 the first duration exceeds {floor:.3f} s")

    def a_prime(x: float) -> float:
        return -4.5 / (1 - 6 * x) ** 2 + 9.5 / (1 - 2 * x) ** 2 - 2 / (1 - 2 * x) ** 3

    def b_prime(x: float) -> float:
        return 9 * pi * sqrt(x) / (1 + 4 * pi * real_power(x, 1.5)) ** 2

    require(
        "Frequency limits", condition=u / 2 ** (2 / 3) > Y_LOWER and y(STABLE) < Y_UPPER
    )
    for left, right, below in ((0.010, 0.020, 0.0098), (0.020, 0.21, 0.019)):
        require("Lower inverse radius", condition=y(below) < left)
        upper = max(0.0, a_prime(below))
        lower = min(b_prime(left), b_prime(right))
        require("Slope ordering", condition=upper < lower)
        print(f"{left} to {right}, upper slope {upper:.6f}, lower slope {lower:.6f}")


def solve(pieces: int) -> tuple[float, ...]:
    """Find the scale giving the measured first duration with equal counts."""
    left, right = 0.016, 0.018
    require("Lower scale", condition=duration(25, left, pieces, short=False) > FIRST)
    require("Upper scale", condition=duration(25, right, pieces, short=False) < FIRST)
    for _ in range(42):
        middle = (left + right) / 2
        if duration(25, middle, pieces, short=False) > FIRST:
            left = middle
        else:
            right = middle
    return (left, *report(left, EQUAL, pieces, short=False))


def report(scale: float, eta: float, pieces: int, *, short: bool) -> tuple[float, ...]:
    """Print the four durations and three normalized ratios."""
    d = [
        duration(f, scale, pieces, short=short) * EQUAL / eta
        for f in (25, 50, 100, 200)
    ]
    ratios = tuple(2 ** (8 / 3) * d[i + 1] / d[i] for i in range(3))
    print("Short" if short else "Full", pieces, f"Y = {scale:.9f}", f"eta = {eta:.7f}")
    print("Durations", *(f"{t:.7f}" for t in d))
    print("Ratios", *(f"{r:.7f}" for r in ratios))
    return ratios


def check_legs() -> None:
    """Check the endpoint estimates in how_far_back.md."""
    step = 2 ** (2 / 3)

    def average(power: float) -> float:
        n = power - 8 / 3
        return (1 - real_power(0.5, n)) / n * (8 / 3) / (2 ** (8 / 3) - 1)

    lo, hi = 0.016, 0.0525
    c = 3 * average(2 / 3)
    p = (step - 1) * c
    r = 2 * pi * average(1)
    print("Short form, c, p, r", c, p, r)
    print("Three legs require Y below", (p / (3 * r)) ** 2)
    numer = min(p * x - r * x**1.5 for x in (lo, hi))
    print("One leg, early ratio above", 1 + numer / (1 + c * hi))
    print("Short form, upper stable endpoint", y(STABLE) / 4)


def check_full_legs() -> None:
    """Check the endpoints for the full circular expression."""
    step = 2 ** (2 / 3)
    lo = 0.016
    maximum_lag = 2 * lo * sqrt(step) / (1 - 2 * lo * step)
    print("Full form for small Y, largest possible lag term", maximum_lag)
    floor = 5 / (96 * pi * F0 * EQUAL * lo**2.5) * 3 / 8 * (2 ** (8 / 3) - 1)
    print("Minimum first duration in s", floor * H0_FLOOR / (1 + maximum_lag))

    split = 0.03
    print("Full form with one leg, early endpoint ratios")
    for x in (Y_LOWER, split):
        print(x, factor(step * x, short=False, legs=1) / factor(x, short=False, legs=1))
    u = inverse(split)
    slope_a = -4.5 / (1 - 6 * u) ** 2 + 9.5 / (1 - 2 * u) ** 2 - 2 / (1 - 2 * u) ** 3
    slope_b = 4.5 * pi * sqrt(split) / (1 + 2 * pi * split**1.5) ** 2
    print(
        "At y = 0.03, slope of A with respect to u and of B with respect to y",
        slope_a,
        slope_b,
    )
    for pieces in (128, 256):
        d3, d4 = (duration(f, split, pieces, short=False, legs=1) for f in (100, 200))
        d1, d2 = (duration(f, lo, pieces, short=False) for f in (25, 50))
        print(pieces, "one leg, later ratio at Y = 0.03", 2 ** (8 / 3) * d4 / d3)
        print(pieces, "two legs, early ratio at Y = 0.016", 2 ** (8 / 3) * d2 / d1)
        early, following = (duration(f, 0.020, pieces, short=False) for f in (25, 50))
        print(
            pieces,
            "two legs, early ratio at Y = 0.020",
            2 ** (8 / 3) * following / early,
        )


if __name__ == "__main__":
    check_legs()
    check_full_legs()
    check_sum()
    check_scale()
    first = solve(128)
    second = solve(256)
    require(
        "Quadrature disagreement",
        condition=max(abs(a - b) for a, b in zip(first, second, strict=True))
        < RATIO_TOLERANCE,
    )
    require(
        "Ratio limit",
        condition=all(
            a < limit for a, limit in zip(second[1:], RATIO_CEILINGS, strict=True)
        ),
    )
    # Fitted in checks/returns.md. No further matching to individual intervals.
    scale = 0.01850013
    report(scale, 0.18963283, 256, short=True)
    print("Peak in Hz", F0 / (4 * pi**2 * scale) ** 1.5)
