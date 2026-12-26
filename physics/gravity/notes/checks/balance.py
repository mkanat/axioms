"""A first-order encounter. See Double the track, Both bodies move.

Use only comparisons of lengths of linear combinations of the starting
separation X and the free steps v, w. The calculation returns coefficients
on those same three vectors. Numbers of gaps and ticks are dimensionless.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING or __package__:
    from .receiver import Band, RefineError, averages_series
else:
    from receiver import Band, RefineError, averages_series

type Ask = Callable[[int, int, int, Fraction], int]
type Vector = tuple[Fraction, Fraction, Fraction]


class Body(NamedTuple):
    """K and L per unit companion strength. Other entries per unit pair weight."""

    speed: Vector
    move: Vector
    share: Vector
    rate: Fraction
    arm: Vector


class Encounter(NamedTuple):
    """Transfer is counted positively for the first body and negatively for the second."""

    first: Body
    second: Body
    transfer: Vector
    bits: int
    error: Fraction

    def reactions(self, start: Encounter) -> tuple[Vector, Vector]:
        """Momentum changes per unit pair weight between readings of this run."""

        def shift(previous: Body, current: Body, sign: int) -> Vector:
            def change(j: int) -> Fraction:
                return (
                    sign * (self.transfer[j] - start.transfer[j])
                    + previous.share[j]
                    - current.share[j]
                )

            return change(0), change(1), change(2)

        return shift(start.first, self.first, 1), shift(start.second, self.second, -1)


@dataclass(frozen=True, slots=True)
class _Vec:
    x: Band
    v: Band
    w: Band

    def __add__(self, a: _Vec) -> _Vec:
        return _Vec(self.x + a.x, self.v + a.v, self.w + a.w)

    def __sub__(self, a: _Vec) -> _Vec:
        return self + a * (-1)

    def __mul__(self, a: Band | int) -> _Vec:
        return _Vec(self.x * a, self.v * a, self.w * a)


class _Line(NamedTuple):
    velocity: _Vec
    s: Band
    start_dot: Band
    along: Band
    height: Band
    inverse: Band


class _Geometry(NamedTuple):
    x: _Vec
    square: Band
    gap: Band
    normal: _Vec
    q: Band
    first: _Line
    second: _Line

    def combine(self) -> _Pair:
        a, b = self.first, self.second
        gamma = 1 / (a.s.sqrt() * b.s.sqrt())
        e = self.q * gamma
        m = (2 * e * e - 1) / gamma
        delta = (self.q * self.q - a.s * b.s).nonnegative()
        d = self.q + a.along * b.along + a.height * b.height
        return _Pair(gamma, e, m, delta, d)

    def base(self, pair: _Pair) -> _Vec:
        def side(line: _Line) -> _Vec:
            return (line.velocity - self.normal * line.along) * line.inverse

        return (side(self.first) + side(self.second)) * (-1 / pair.d)

    def angle(self, pair: _Pair, bits: int) -> Band:
        a, b = self.first, self.second
        m, n = b.s.sqrt(), a.s.sqrt()
        zeta = (a.along * m + b.along * n) / (a.height * m + b.height * n)
        e = pair.e
        g = 2 * e * e - 1
        z = ((e - 1) / (e + 1) * zeta * zeta).nonnegative()
        f, df = averages_series(z, bits)
        return (
            -2
            * zeta
            * (
                (4 * e - g / (e + 1)) * f
                + g * 2 * zeta * zeta / ((e + 1) * (e + 1)) * df
            )
            / (e + 1)
        )


class _Pair(NamedTuple):
    gamma: Band
    e: Band
    m: Band
    delta: Band
    d: Band


class _Path(NamedTuple):
    first: _Vec
    last: _Vec
    inner: Band
    outer: Band
    inverse: Band
    ratio: Band
    factor: Band
    n: int

    def impulse(self, source: _Line, m: Band) -> _Vec:
        first = (self.first * source.s + source.velocity * self.inner) * self.inverse
        last = (self.last * source.s + source.velocity * self.outer) * source.inverse
        return (first + last) * (-m * self.factor)

    def motion(
        self, a: _Line, b: _Line, q: Band, coefficients: tuple[Band, Band]
    ) -> tuple[_Vec, _Vec]:
        if self.n == 0:
            zero = self.first * 0
            return zero, zero
        u = a.velocity - b.velocity
        start_y = (self.first - u * (self.inner / b.s)) * self.inverse
        end_y = (self.last - u * (self.outer / b.s)) * b.inverse
        strength = (2 * q * q / b.s - a.s) * b.s * b.s.sqrt()
        drift = 4 * q / b.s.sqrt()
        speed = (start_y + end_y) * (-strength * self.factor) + u * (
            drift * (self.inverse - b.inverse)
        )
        series, slope = coefficients
        r = self.ratio
        moment = 4 * r * r * r * q * slope / b.s
        move = start_y * (-self.n * strength * self.factor) + u * (
            drift * (self.n * self.inverse - 2 * r * series) - strength * moment
        )
        return speed, move


@dataclass(frozen=True, slots=True)
class _Trial:
    n: int
    radius: int
    ticks: int

    def vector(self, y: _Vec, budget: Band) -> Vector:
        # The initial separation is at most radius and both speeds are below one.
        if self.radius * y.x.width() + y.v.width() + y.w.width() > 2 * budget.lo:
            raise RefineError
        return y.x.midpoint(), y.v.midpoint(), y.w.midpoint()

    @staticmethod
    def scalar(a: Band, budget: Band) -> Fraction:
        if a.width() > 2 * budget.lo:
            raise RefineError
        return a.midpoint()

    def geometry(self, ask: Ask) -> _Geometry:
        grid = 1 << self.n

        def length(i: int, j: int, k: int) -> Band:
            lo, hi = 0, (self.radius + 2) * grid
            while lo <= hi:
                m = (lo + hi) // 2
                side = ask(i, j, k, Fraction(m, grid))
                if side == 0:
                    return Band(grid, m, m)
                if side > 0:
                    lo = m + 1
                else:
                    hi = m - 1
            if hi < 0 or lo > (self.radius + 2) * grid:
                raise ValueError("Length outside the input bounds")
            return Band(grid, hi, lo)

        def square(i: int, j: int, k: int) -> Band:
            a = length(i, j, k)
            return a * a

        t = self.ticks
        xr = square(1, 0, 0)
        vv, ww, uu = square(0, 1, 0), square(0, 0, 1), square(0, 1, -1)
        q = 1 - (vv + ww - uu) / 2
        xv = (square(1, 1, 0) - xr - vv) / 2
        xw = (xr + ww - square(1, 0, -1)) / 2
        r = (xr + 2 * t * (xv - xw) + t * t * uu).sqrt()
        return self.drawing(xr, q, r, (1 - vv, xv), (1 - ww, xw))

    def drawing(
        self,
        xr: Band,
        q: Band,
        r: Band,
        first: tuple[Band, Band],
        second: tuple[Band, Band],
    ) -> _Geometry:
        one, zero = r.integer(1), r.integer(0)
        x, v, w = _Vec(one, zero, zero), _Vec(zero, one, zero), _Vec(zero, zero, one)
        normal = (x + (v - w) * self.ticks) * (1 / r)

        def line(direction: _Vec, item: tuple[Band, Band], sign: int) -> _Line:
            s, dot = item
            proj = (dot + sign * self.ticks * (q - s)) / r
            h = (s + proj * proj).sqrt()
            return _Line(direction, s, dot, proj, h, 1 / (r * h))

        return _Geometry(x, xr, r, normal, q, line(v, first, 1), line(w, second, -1))

    def path(
        self, scene: _Geometry, pair: _Pair, sign: int
    ) -> tuple[_Path, tuple[Band, Band]]:
        a, b = (scene.first, scene.second) if sign == 1 else (scene.second, scene.first)
        x = scene.x * sign
        n = self.ticks
        end = x + (a.velocity - b.velocity) * n
        dot0 = b.start_dot * sign
        dot1 = b.along * sign * scene.gap
        start = (b.s * scene.square + dot0 * dot0).sqrt()
        total = start + 1 / b.inverse
        z = pair.delta * n * n / (total * total)
        terms = averages_series(z, self.n)
        factor = 2 * n / (total * total * (1 - z))
        return _Path(x, end, dot0, dot1, 1 / start, n / total, factor, n), terms

    def receive(
        self, scene: _Geometry, pair: _Pair, sign: int, tol: Band
    ) -> tuple[Body, _Vec]:
        a, b = (scene.first, scene.second) if sign == 1 else (scene.second, scene.first)
        path, terms = self.path(scene, pair, sign)
        dc = a.velocity * (pair.m / a.s + 2 * b.s * pair.gamma) - b.velocity * (
            4 * scene.q * pair.gamma
        )
        share = dc * b.inverse - scene.base(pair) * (pair.m / 2)
        de = a.velocity * (pair.e / a.s) - b.velocity * pair.gamma
        dt = (scene.normal + a.velocity * (a.along / a.s)) * (1 / a.height)
        arm = (de * scene.angle(pair, self.n) - dt * (pair.m / pair.d)) * (
            tol.integer(sign) / 2
        )
        speed, move = path.motion(a, b, scene.q, terms)
        body = Body(
            self.vector(speed, tol * a.s * a.s.sqrt()),
            self.vector(move, tol * a.s.sqrt()),
            self.vector(share, tol),
            self.scalar(pair.m * b.inverse, tol),
            self.vector(arm, tol),
        )
        return body, path.impulse(b, pair.m)

    def evaluate(self, ask: Ask, extra_bits: int) -> Encounter:
        scene = self.geometry(ask)
        pair = scene.combine()
        size = (1 + self.radius + self.ticks) ** 3 << extra_bits
        one = scene.q.integer(1)
        tol = one / size
        if tol.lo <= 0:
            raise RefineError
        first, to_first = self.receive(scene, pair, 1, tol)
        second, to_second = self.receive(scene, pair, -1, tol)
        transfer = self.vector((to_first - to_second) * (one / 2), tol)
        return Encounter(first, second, transfer, self.n, Fraction(1, size))


def encounter(ticks: int, ask: Ask, *, extra_bits: int = 0) -> Encounter:
    """Compare |i X + j v + k w| with r using ask(i,j,k,r) in {-1,0,1}.

    X points from the second to the first body at setup. v, w are the
    first and second free steps in the same drawing. The two source
    lines must already cover all arrivals. Check a conservative separation
    condition on the free trials. For validation extra_bits divides the error
    allowance by a further power of two.
    """
    if extra_bits < 0:
        raise ValueError("Negative precision increment")
    if ticks < 0 or ask(0, 1, 0, Fraction(1)) >= 0 or ask(0, 0, 1, Fraction(1)) >= 0:
        raise ValueError("Need a nonnegative duration and two subluminal trials")
    for t in range(ticks + 1):
        if ask(1, t, -t, Fraction(2)) <= 0:
            raise ValueError(
                "Use free trials separated by more than two gaps at each mark"
            )
    low, high = 2, 4
    while ask(1, 0, 0, Fraction(high)) > 0:
        low, high = high, 2 * high
    while high - low > 1:
        mid = (low + high) // 2
        if ask(1, 0, 0, Fraction(mid)) > 0:
            low = mid
        else:
            high = mid
    bits = 1
    while True:
        try:
            return _Trial(bits, high, ticks).evaluate(ask, extra_bits)
        except RefineError:
            bits *= 2
