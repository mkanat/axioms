"""Motion from two pairs of ends. See Empty space at every mark.

The inputs use the receiver.py convention. In this file v is the receiver
and w is the source. The three output coefficients multiply P-A, v and w.
All scalar and vector errors are absolute.
"""

from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from .receiver import Compare

if TYPE_CHECKING or __package__:
    from .receiver import Band, RefineError, averages_series
else:
    from receiver import Band, RefineError, averages_series

type Vector = tuple[Fraction, Fraction, Fraction]


class Amount(NamedTuple):
    """Change of the endpoint sum per unit pair weight. The bodies gain its negative."""

    energy: Fraction
    momentum: Vector


class Path(NamedTuple):
    """Displacement and delay per unit source strength."""

    move: Vector
    delay: Fraction


class Result(NamedTuple):
    """Velocity change per unit source strength. Light has no massive pair entry."""

    speed: Vector
    pair: Amount | None
    path: Path
    bits: int


class _Values(NamedTuple):
    # The four inputs are squared spatial lengths.
    x: Band
    y: Band
    z: Band
    t: Band
    s: Band
    c: Band

    def square(self, i: int, j: int) -> Band:
        return (self.x, self.y, self.z, self.t)[i + 2 * j]

    def line(self, d: int, *, light: bool) -> _Line:
        q = 1 - (self.y + self.z - self.t - self.x) / 2
        a = (self.y - self.x - (1 - self.s)) / 2
        b = (self.x - self.z + 1 - self.c) / 2
        return _Line(d, self, q, d - a, d - b, light)


class _Phase(NamedTuple):
    delay: Band
    along: Band
    projection: Band


class _Tip(NamedTuple):
    # Before arrival, inverse=1/rho_w and factor=1/D. Both are zero
    # after arrival. For massive bodies rate is z, theta is Y/(D rho_v).
    # Light uses the corresponding limiting combinations in light_path.
    inverse: Band
    factor: Band
    rate: Band
    theta: Band
    along: Band
    projection: Band
    energy: Band


class _Side(NamedTuple):
    # Coefficients on P-A, v and w of v R^0 - R, and two scalars.
    x: Band
    v: Band
    w: Band
    inverse: Band
    energy: Band

    def __sub__(self, other: _Side) -> _Side:
        return _Side(
            self.x - other.x,
            self.v - other.v,
            self.w - other.w,
            self.inverse - other.inverse,
            self.energy - other.energy,
        )


class _Line(NamedTuple):
    d: int
    data: _Values
    q: Band
    a: Band
    b: Band
    light: bool

    def tip(self, i: int, j: int) -> _Tip:
        t = self.d + i - j
        y = self.data.square(i, j) - t * t
        zero = y.integer(0)
        if y.hi <= 0:
            return _Tip(zero, zero, y.integer(1), zero, zero, zero, zero)
        if y.lo <= 0:
            raise RefineError
        a = self.a + self.data.s * i - self.q * j
        b = self.b + self.q * i - self.data.c * j
        r = (self.data.s * y + a * a).sqrt()
        h = (self.data.c * y + b * b).sqrt()
        f = 1 / (self.q * y + a * b + r * h)
        ratio = zero if self.light else a / r
        energy = zero if self.light else (y * (1 / r + 1 / h) + t * (ratio + b / h)) * f
        if self.light:
            return _Tip(
                1 / h,
                f,
                (a * h + r * b) * f,
                h * f,
                y * f / h,
                (ratio + b / h) * f,
                energy,
            )
        ss, cc = self.data.s.sqrt(), self.data.c.sqrt()
        z = (a * cc + b * ss) / (r * cc + h * ss)
        return _Tip(1 / h, f, z, y * f / r, y * f / h, (ratio + b / h) * f, energy)

    def sign(self, j: int) -> Band:
        a = self.a - self.q * j
        if a.lo > 0:
            return a.integer(1)
        if a.hi < 0:
            return a.integer(-1)
        return Band(a.scale, -a.scale, a.scale)

    def side(self, j: int) -> _Side:
        beg = self.tip(0, j)
        end = self.tip(1, j)
        along = end.along - beg.along
        projection = end.projection - beg.projection
        if self.light:
            # For a light trial, a is constant on this side. If a=0
            # the two factors agree. Enclose the unknown sign until
            # the product is narrow enough, even at exact equality.
            projection += self.sign(j) * (end.factor - beg.factor)
        return _Side(
            -projection,
            along + (self.d - j) * projection,
            -along + j * projection,
            end.inverse - beg.inverse,
            end.energy - beg.energy,
        )

    def phase(self, tip: _Tip, m: Band) -> _Phase:
        s, c = self.data.s.sqrt(), self.data.c.sqrt()
        e = self.q / (s * c)
        g = 2 * e * e - 1
        z = tip.rate
        arg = ((e - 1) / (e + 1) * z * z).nonnegative()
        f, df = averages_series(arg, self.q.scale.bit_length() - 1)
        a = 2 * z / (e + 1)
        delay = s * a * g * f
        along = (
            a
            * ((4 * e - g / (e + 1)) * f + g * 2 * z * z / ((e + 1) * (e + 1)) * df)
            / c
        )
        return _Phase(delay, along, m * tip.theta)

    def light_path(self, j: int, m: Band) -> _Side:
        first, last = self.tip(0, j), self.tip(1, j)
        a = self.a - self.q * j
        b = self.b - self.data.c * j
        zero = a.integer(0)
        if first.inverse.hi == 0:
            return _Side(zero, zero, zero, zero, zero)
        jump = zero
        if last.inverse.hi == 0:
            jump = 1 / a
            length = (self.data.square(0, j) - (self.d - j) ** 2) * jump / 2
            h = b + length * self.q
        else:
            length = a.integer(1)
            h = 1 / last.inverse
        ratio = length / (1 / first.inverse + h)
        f, _ = averages_series(
            (self.q * self.q * ratio * ratio).nonnegative(), a.scale.bit_length() - 1
        )
        delay = 2 * m * ratio * f
        along = (
            (2 * (first.rate - last.rate) + 4 * self.q * first.inverse)
            / self.data.c.sqrt()
            - delay / self.q
            - m * first.along
        )
        diff = self.sign(j) * (last.factor - first.factor)
        projection = (
            m / self.q * (jump + last.theta - first.theta + (b + self.q) * diff)
            - m * first.projection
        )
        return _Side(
            -projection,
            along + (self.d - j) * projection,
            -along + j * projection,
            first.inverse,
            delay,
        )

    def displacement(self, j: int, m: Band) -> _Side:
        if self.light:
            return self.light_path(j, m)
        first = self.tip(0, j)
        beg = self.phase(first, m)
        end = self.phase(self.tip(1, j), m)
        drift = 4 * self.q * first.inverse / self.data.c.sqrt()
        along = beg.along - end.along - m * first.along + drift
        projection = beg.projection - end.projection - m * first.projection
        return _Side(
            -projection,
            along + (self.d - j) * projection,
            -along + j * projection,
            first.inverse,
            end.delay - beg.delay,
        )

    def result(self, goal: int) -> Result:
        z = self.side(1) - self.side(0)
        m = (2 * self.q * self.q - self.data.s * self.data.c) / self.data.c.sqrt()
        drift = 4 * self.q * z.inverse / self.data.c.sqrt()

        def vector(x: Band, v: Band, w: Band) -> Vector:
            size = (self.d + 3) * x.width() + v.width() + w.width()
            if size * goal > 2 * x.scale:
                raise RefineError
            return x.midpoint(), v.midpoint(), w.midpoint()

        speed = vector(m * z.x, m * z.v - drift, m * z.w + drift)
        y = self.displacement(1, m) - self.displacement(0, m)
        if y.energy.width() * goal > 2 * m.scale:
            raise RefineError
        path = Path(vector(y.x, y.v, y.w), y.energy.midpoint())
        pair = None
        if not self.light:
            k = m / self.data.s.sqrt()
            energy = k * z.energy
            if energy.width() * goal > 2 * k.scale:
                raise RefineError
            pair = Amount(
                energy.midpoint(), vector(-k * z.x, k * (z.energy - z.v), -k * z.w)
            )
        return Result(speed, pair, path, self.q.scale.bit_length() - 1)


def _values(d: int, ask: Compare, n: int) -> _Values:
    scale = 1 << n

    def square(j: int, i: int = 0) -> Band:
        lo, hi = 0, (d + 3) * scale
        while lo <= hi:
            m = (lo + hi) // 2
            side = ask(j, Fraction(i), Fraction(m, scale))
            if side == 0:
                x = Band(scale, m, m)
                return x * x
            if side > 0:
                lo = m + 1
            else:
                hi = m - 1
        if hi < 0 or lo > (d + 3) * scale:
            raise ValueError("Inconsistent length comparisons")
        x = Band(scale, hi, lo)
        return x * x

    return _Values(
        square(0), square(0, 1), square(1), square(1, 1), 1 - square(3), 1 - square(2)
    )


def change(d: int, ask: Compare, *, extra_bits: int = 0) -> Result:
    """Read K, L and the delay. Massive receivers also get the pair change.

    As in receiver.update, d is the age of the beginning of the source
    step. The bodies must stay apart. Ties are read just after arrival.
    For a finer check divide the tolerance by 2**extra_bits.
    """
    zero, one = Fraction(0), Fraction(1)
    speed = ask(3, zero, one)
    if d < 1 or speed > 0 or ask(2, zero, one) >= 0 or extra_bits < 0:
        raise ValueError("Invalid age, speed or extra precision")
    start, end = ask(0, zero, Fraction(d)), ask(0, one, Fraction(d + 1))
    old, new = ask(1, zero, Fraction(d - 1)), ask(1, one, Fraction(d))
    if speed == 0 and ((start == 0 and end == 0) or (old == 0 and new == 0)):
        raise ValueError("A light trial rides a front")
    if end > 0 or old <= 0:
        empty = (zero, zero, zero)
        return Result(
            empty,
            None if speed == 0 else Amount(zero, empty),
            Path(empty, zero),
            0,
        )
    goal = (1 + d) ** 3 << extra_bits
    n = 1
    while True:
        try:
            return _values(d, ask, n).line(d, light=speed == 0).result(goal)
        except RefineError:
            n *= 2
