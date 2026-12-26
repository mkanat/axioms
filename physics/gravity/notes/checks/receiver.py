"""One receiver step in a weak field. See the gravity notes, Double the track.

The physical input is a length comparison, not a vector of real coordinates.
For each source segment A -> B of age d at P, produce rational coefficients
on X = P - A - d v and u = w - v, where v = B - A and w is the incoming
receiver step. For a massive source multiply by its rest strength. For
a light source use its energy in the receiver drawing times chi.
Run the checks in track.md for examples and an independent integration.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
from typing import NamedTuple

type Compare = Callable[[int, Fraction, Fraction], int]


class Change(NamedTuple):
    """Two vector corrections, delay and initial reading per unit strength."""

    speed_x: Fraction
    speed_u: Fraction
    move_x: Fraction
    move_u: Fraction
    delay: Fraction
    start: Fraction
    bits: int


class _RefineError(Exception):
    """The current lower bound cannot yet certify a positive denominator."""


@dataclass(frozen=True, slots=True)
class _Band:
    """Closed interval [lo/scale, hi/scale], rounded out on a common mesh."""

    scale: int
    lo: int
    hi: int

    def integer(self, k: int) -> _Band:
        return _Band(self.scale, k * self.scale, k * self.scale)

    def other(self, b: int | _Band) -> _Band:
        if isinstance(b, int):
            return self.integer(b)
        if self.scale != b.scale:
            raise ValueError("Mixed interval scales")
        return b

    def __neg__(self) -> _Band:
        return _Band(self.scale, -self.hi, -self.lo)

    def __add__(self, b: int | _Band) -> _Band:
        c = self.other(b)
        return _Band(self.scale, self.lo + c.lo, self.hi + c.hi)

    def __radd__(self, b: int) -> _Band:
        return self + b

    def __sub__(self, b: int | _Band) -> _Band:
        return self + (-b)

    def __rsub__(self, b: int) -> _Band:
        return -self + b

    def __mul__(self, b: int | _Band) -> _Band:
        c = self.other(b)
        f = (self.lo * c.lo, self.lo * c.hi, self.hi * c.lo, self.hi * c.hi)
        return _Band(self.scale, min(f) // self.scale, -(-max(f) // self.scale))

    def __rmul__(self, b: int) -> _Band:
        return self * b

    def __truediv__(self, b: int | _Band) -> _Band:
        c = self.other(b)
        if c.lo <= 0:
            raise _RefineError
        x = self.scale * self.lo // (c.hi if self.lo >= 0 else c.lo)
        y = -((-self.scale * self.hi) // (c.lo if self.hi >= 0 else c.hi))
        return _Band(self.scale, x, y)

    def __rtruediv__(self, b: int) -> _Band:
        return self.integer(b) / self

    def nonnegative(self) -> _Band:
        if self.hi < 0:
            raise ValueError("Inconsistent length bounds")
        return _Band(self.scale, max(0, self.lo), self.hi)

    def sqrt(self) -> _Band:
        lower, upper = max(0, self.lo) * self.scale, self.hi * self.scale
        k = isqrt(upper)
        return _Band(self.scale, isqrt(lower), k + (k * k != upper))

    def midpoint(self) -> Fraction:
        return Fraction(self.lo + self.hi, 2 * self.scale)

    def width(self) -> int:
        return self.hi - self.lo


def _series(z: _Band, n: int) -> tuple[_Band, _Band]:
    """Enclose F(z) and its derivative, including the two positive tails."""
    if z.hi >= z.scale:
        raise _RefineError
    a, b, p = z.integer(1), z.integer(0), z.integer(1)
    for j in range(1, n + 1):
        b += j * p / (2 * j + 1)
        p *= z
        a += p / (2 * j + 1)
    a += _Band(z.scale, 0, (p * z / ((2 * n + 3) * (1 - z))).hi)
    b += _Band(z.scale, 0, (p / (2 * (1 - z))).hi)
    return a, b


def _log_ratio(increase: _Band, n: int) -> _Band:
    """Bound log(1 + increase) with a series argument at most 1/9."""
    times = 1
    while increase.hi > increase.scale:
        increase = (1 + increase).sqrt() - 1
        times *= 2
    z = increase / (2 + increase)
    series, _ = _series(z * z, n)
    return 2 * times * z * series


class _Tip(NamedTuple):
    y: _Band
    r: _Band
    front: bool


class _Track(NamedTuple):
    d: int
    c: _Band
    s: _Band
    p: _Band
    q: _Band
    slope: _Band
    first: _Tip
    last: _Tip

    def ray_end(self, j: int, end: _Tip) -> tuple[_Band, _Band]:
        """Combine the boundary change and the endpoint of the interior term."""
        y, h, front = end
        if h.hi <= 0:
            raise ValueError("Receiver on the source ray")
        b = (1 - 2 * j) * 2 * self.q / h
        if not front:
            return h.integer(0), b
        jump = b * self.q / (self.slope - j * self.q + self.s * y)
        return -jump, jump * (self.d - j) - b

    def ray(self, n: int) -> Change:
        """Light has no rest frame. Use H = p + q*y at both tips."""
        a, b = self.ray_end(0, self.first)
        e, f = self.ray_end(1, self.last)
        length = (self.last.y - self.first.y).nonnegative()
        increase = self.q.nonnegative() * length / self.first.r
        log_ratio = _log_ratio(increase, n)
        x, y = 1 - self.first.y, 1 - self.last.y
        start = (
            self.q.integer(0)
            if self.first.front
            else 2 * self.q * self.q / self.first.r
        )
        return self.result(
            (a + e, b + f),
            (x * a + y * e, x * b + y * f - 2 * log_ratio),
            2 * self.q * log_ratio,
            start,
            n,
        )

    def averages(self, n: int) -> tuple[_Band, _Band, _Band]:
        length = (self.last.y - self.first.y).nonnegative()
        span = self.first.r + self.last.r
        speed2 = (self.q * self.q / self.c - self.s).nonnegative()
        ratio = length / span
        z = ratio * ratio * speed2
        f, g = _series(z, n)
        integral = 2 * ratio * f
        factor = 2 * ratio / (span * (1 - z))
        moment = 4 * ratio * ratio * ratio * self.q * g / self.c
        return integral, factor, moment

    def endpoint(
        self, j: int, end: _Tip, factor: _Band, energy: _Band
    ) -> tuple[_Band, _Band]:
        y, r, front = end
        ax = -energy * factor / r
        au = ax * ((self.p + self.q * y) / self.c - self.d)
        if front:
            jump = (1 - 2 * j) * energy / (r * (self.slope - j * self.q + self.s * y))
            ax -= jump
            au += jump * (self.d - j)
        return ax, au

    def change(self, n: int) -> Change:
        if self.c.hi == 0:
            return self.ray(n)
        energy = 2 * self.q * self.q / self.c - self.s
        integral, factor, moment = self.averages(n)
        a, b = self.endpoint(0, self.first, factor, energy)
        e, f = self.endpoint(1, self.last, factor, energy)
        h = 4 * self.q / self.c
        first = self.c.integer(0) if self.first.front else 1 / self.first.r
        last = self.c.integer(0) if self.last.front else 1 / self.last.r
        kx = a + e
        ku = b + f + h * (first - last)
        lx = (1 - self.first.y) * a + (1 - self.last.y) * e
        lu = (
            (1 - self.first.y) * b
            + (1 - self.last.y) * f
            + h * (first - integral)
            - energy * moment
        )
        return self.result((kx, ku), (lx, lu), energy * integral, energy * first, n)

    def result(
        self,
        velocity: tuple[_Band, _Band],
        displacement: tuple[_Band, _Band],
        delay: _Band,
        start: _Band,
        n: int,
    ) -> Change:
        kx, ku = velocity
        lx, lu = displacement
        self.check(kx, ku)
        self.check(lx, lu)
        return Change(
            kx.midpoint(),
            ku.midpoint(),
            lx.midpoint(),
            lu.midpoint(),
            self.scalar(delay),
            self.scalar(start),
            n,
        )

    def scalar(self, delay: _Band) -> Fraction:
        if delay.width() * (1 + self.d) ** 3 > 2 * delay.scale:
            raise _RefineError
        return delay.midpoint()

    def check(self, x: _Band, u: _Band) -> None:
        # |X| <= 2(d+1), |w-v| <= 2. A midpoint errs by at most
        # half a width. Test K and L separately in units of one gap.
        if ((self.d + 1) * x.width() + u.width()) * (1 + self.d) ** 3 > x.scale:
            raise _RefineError


def _trial(d: int, ask: Compare, n: int, *, left: bool, right: bool) -> Change:
    scale = 1 << n

    def bracket(upper: int, test: Callable[[Fraction], int]) -> _Band:
        lo, hi = 0, upper * scale
        while lo <= hi:
            k = (lo + hi) // 2
            result = test(Fraction(k, scale))
            if result == 0:
                return _Band(scale, k, k)
            if result > 0:
                lo = k + 1
            else:
                hi = k - 1
        if not 0 <= hi < lo <= upper * scale:
            raise ValueError("Inconsistent comparisons")
        return _Band(scale, hi, lo)

    def entry(j: int, y: int, t: int) -> _Band:
        length = bracket(d + 3, lambda r: ask(j, Fraction(y), r))
        return length.integer(t * t) - length * length

    # All four source-receiver lengths are at most d+3. The front
    # from A reaches P or a point at most one unit away by age d+1.
    # The sharper bound at the far end uses |P+w-A| <= d+1.
    a, b = entry(0, 0, d), entry(1, 0, d - 1)
    c, s = entry(2, 0, 1), entry(3, 0, 1)
    m, end = entry(0, 1, d + 1), entry(1, 1, d)
    y0 = a.integer(0) if left else bracket(1, lambda y: ask(0, y, d + y))
    y1 = a.integer(1) if right else bracket(1, lambda y: ask(1, y, d - 1 + y))

    p = (a - b + c) / 2
    q = (m - end - a + b) / 2
    slope = (m - a - s) / 2

    def tip(y: _Band, *, front: bool) -> _Tip:
        h = p + q * y
        if c.hi == 0:
            return _Tip(y, h, front)
        r = (h * h / c - (a + 2 * slope * y + s * y * y)).sqrt()
        return _Tip(y, r, front)

    return _Track(
        d, c, s, p, q, slope, tip(y0, front=not left), tip(y1, front=not right)
    ).change(n)


def update(d: int, ask: Compare, *, minimum_bits: int = 1) -> Change:
    """Use comparisons ask(j,y,r) with r in signal gaps.

    Return -1, 0, +1 for a spatial length less than, equal to, or greater
    than r. For j = 0 or 1 compare P+y*w to A or B, respectively.
    For j = 2 compare the length of v, for j = 3 the length of w.
    d is the number of marks from A to P. Use completed source steps.
    Require isolated crossings away from the source and, for light,
    away from the straight continuation of the source ray. Multiply the
    delay by source strength and receiver phase rate to get phase.
    The start reading is alpha at P, for setting the initial light speed.
    For checking the precision only, minimum_bits can request extra work.
    """
    zero, one = Fraction(0), Fraction(1)
    if d < 1 or ask(2, zero, one) > 0 or ask(3, zero, one) > 0:
        raise ValueError("Need a completed source step and both speeds <= 1")

    def side(j: int, y: Fraction) -> int:
        return ask(j, y, d - j + y)

    a, m, b, end = side(0, zero), side(0, one), side(1, zero), side(1, one)
    if ask(3, zero, one) == 0 and ((a == 0 and m == 0) or (b == 0 and end == 0)):
        raise ValueError("The receiver follows a front for a whole step")
    if m > 0 or b <= 0:
        return Change(zero, zero, zero, zero, zero, zero, 0)
    n = 1
    while True:
        if n >= minimum_bits:
            with suppress(_RefineError):
                return _trial(d, ask, n, left=a <= 0, right=end > 0)
        n *= 2


# Both receiver calculations use the same outward rounding and series tails.
Band = _Band
RefineError = _RefineError
averages_series = _series
