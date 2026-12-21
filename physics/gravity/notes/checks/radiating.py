"""Finite weak loss for a slow pair. See the note on the outgoing wave.

The scalar inputs are length comparisons. Outputs are coefficients on
the actual separation x and the relative step v. The two angular outputs
are coefficients on their cross product. All energies and angular momenta
are per unit of reduced inertia. No Cartesian axes are needed as input.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING or __package__:
    from .receiver import Band, RefineError
else:
    from receiver import Band, RefineError

Compare = Callable[[int, Fraction], int]


class Reading(NamedTuple):
    """Rational answers with errors bounded as in the accompanying note."""

    change_x: Fraction
    change_v: Fraction
    outward: Fraction
    nearby: Fraction
    angular: Fraction
    angular_nearby: Fraction
    bits: int


class Advance(NamedTuple):
    """Position correction to x+v, and the velocity change and balances."""

    move_x: Fraction
    move_v: Fraction
    balance: Reading


def _radius_ratio(base: Band, force: Band, size: Band) -> Band:
    # Solve base*q² + force*q/(1+q) = size with lower and upper
    # coefficients separately. The residual increases for positive q.
    if min(base.lo, size.lo) <= 0 or force.lo < 0:
        raise RefineError
    scale = base.scale

    def bracket(a: int, b: int, c: int) -> tuple[int, int]:
        def residual(i: int) -> int:
            return (a * i * i - c * scale * scale) * (i + scale) + b * i * scale * scale

        lo, hi = 0, scale
        while residual(hi) < 0:
            hi *= 2
        while hi - lo > 1:
            mid = (hi + lo) // 2
            if residual(mid) < 0:
                lo = mid
            else:
                hi = mid
        return lo, hi

    low, _ = bracket(base.hi, force.hi, size.lo)
    _, high = bracket(base.lo, force.lo, size.hi)
    return Band(scale, low, high)


@dataclass(frozen=True, slots=True)
class _Vector:
    a: Band
    b: Band

    def __add__(self, other: _Vector) -> _Vector:
        return _Vector(self.a + other.a, self.b + other.b)

    def __sub__(self, other: _Vector) -> _Vector:
        return _Vector(self.a - other.a, self.b - other.b)

    def times(self, c: int | Band) -> _Vector:
        return _Vector(self.a * c, self.b * c)

    def det(self, other: _Vector) -> Band:
        return self.a * other.b - self.b * other.a


@dataclass(frozen=True, slots=True)
class _Table:
    # Upper left block in the basis of x and v. The unused normal
    # eigenvalue is minus its trace, including for the radial limit.
    xx: Band
    xv: Band
    vx: Band
    vv: Band

    def __add__(self, other: _Table) -> _Table:
        return _Table(
            self.xx + other.xx,
            self.xv + other.xv,
            self.vx + other.vx,
            self.vv + other.vv,
        )

    def __sub__(self, other: _Table) -> _Table:
        return _Table(
            self.xx - other.xx,
            self.xv - other.xv,
            self.vx - other.vx,
            self.vv - other.vv,
        )

    def times(self, c: int | Band) -> _Table:
        return _Table(self.xx * c, self.xv * c, self.vx * c, self.vv * c)

    def apply(self, y: _Vector) -> _Vector:
        return _Vector(self.xx * y.a + self.xv * y.b, self.vx * y.a + self.vv * y.b)

    def contract(self, other: _Table) -> Band:
        return (
            self.xx * other.xx
            + self.xv * other.vx
            + self.vx * other.xv
            + self.vv * other.vv
            + (self.xx + self.vv) * (other.xx + other.vv)
        )

    def solve(self, shift: Band, right: _Vector) -> _Vector:
        a, d = self.xx + shift, self.vv + shift
        det = a * d - self.xv * self.vx
        return _Vector(
            (d * right.a - self.xv * right.b) / det,
            (a * right.b - self.vx * right.a) / det,
        )


def _small(u: Band, denominator: int) -> None:
    # Overlap the sufficient region with the exclusion region.
    if denominator * u.hi >= u.scale:
        if 2 * denominator * u.lo > u.scale:
            raise ValueError("Outside the certified short-step region")
        raise RefineError


class _Wave(NamedTuple):
    turn: _Table
    left: _Table
    wave: _Table
    outward: Band
    nearby: Band


class _Trials(NamedTuple):
    xmm: _Vector
    xm: _Vector
    x: _Vector
    xp: _Vector
    xpp: _Vector
    xppp: _Vector

    def moment(self, wave: _Wave, g: Band) -> tuple[Band, Band]:
        # Torque from the quadrupole at the chord midpoint.
        half = g.integer(1) / 2
        previous = (self.xm + self.x).times(half)
        middle = (self.x + self.xp).times(half)
        following = (self.xp + self.xpp).times(half)
        before = previous.det(wave.wave.apply(previous))
        angular = (
            2
            * g
            * (
                before
                + following.det(wave.wave.apply(following))
                - 2 * middle.det(wave.wave.apply(middle))
            )
        )
        nearby = 2 * g * (before - middle.det(wave.left.apply(middle)))
        return angular, nearby

    def endpoint_moment(self, wave: _Wave, g: Band) -> tuple[Band, Band]:
        # 2 B((Q(x)+Q(y))/2, S) in units of x cross v.
        def pair(x: _Vector, y: _Vector, s: _Table) -> Band:
            return x.det(s.apply(x)) + y.det(s.apply(y))

        before = pair(self.xm, self.x, wave.wave)
        middle = pair(self.x, self.xp, wave.wave)
        following = pair(self.xp, self.xpp, wave.wave)
        return (
            g * (before + following - 2 * middle),
            g * (before - pair(self.x, self.xp, wave.left)),
        )


class _Orbit(NamedTuple):
    xx: Band
    xv: Band
    vv: Band
    mass: Band
    g: Band

    def dot(self, x: _Vector, y: _Vector) -> Band:
        return x.a * (self.xx * y.a + self.xv * y.b) + x.b * (
            self.xv * y.a + self.vv * y.b
        )

    def norm(self, x: _Vector) -> Band:
        return self.dot(x, x).nonnegative().sqrt()

    def shape(self, x: _Vector) -> _Table:
        a, b = x.a * self.xx + x.b * self.xv, x.a * self.xv + x.b * self.vv
        f = (x.a * a + x.b * b) / 3
        return _Table(x.a * a - f, x.a * b, x.b * a, x.b * b - f)

    def step(
        self, x: _Vector, v: _Vector, reaction: _Table | None = None
    ) -> tuple[_Vector, _Vector]:
        r = self.norm(x)
        a = self.mass / (2 * r * r * r)
        _small(a, 64)
        _small(self.norm(v) / r, 8)
        one = r.integer(1)
        if reaction is not None:
            _small(reaction.contract(reaction).nonnegative().sqrt(), 8)
        right = x.times(2) + v

        def position(q: Band) -> _Vector:
            shift = one + a / (q * (1 + q))
            total = (
                right.times(1 / shift)
                if reaction is None
                else reaction.solve(shift, right)
            )
            return total - x

        # The map q -> |position(q)|/r has Lipschitz constant < 1/6.
        # Its image is within a fifth of the residual from the root.
        k = r.scale
        q = Band(k, k // 2, 3 * k // 2)
        while True:
            mid = (q.hi + q.lo) // 2
            f = self.norm(position(Band(k, mid, mid))) / r
            error = (max(abs(f.lo - mid), abs(f.hi - mid)) + 4) // 5
            new = Band(k, max(q.lo, f.lo - error), min(q.hi, f.hi + error))
            if new.width() >= q.width():
                break
            q = new
        y = position(q)
        return y, (y - x).times(2) - v

    def endpoint_step(
        self, x: _Vector, v: _Vector, reaction: _Table | None = None
    ) -> tuple[_Vector, _Vector]:
        r = self.norm(x)
        a = self.mass / (2 * r * r * r)
        _small(a, 64)
        _small(self.norm(v) / r, 8)
        one = r.integer(1)
        right = x + v
        base = one
        part = None
        if reaction is not None:
            _small(reaction.contract(reaction).nonnegative().sqrt(), 8)
            trace = reaction.xx + reaction.vv
            # D is traceless within the orbital plane.
            d = (reaction.xx - reaction.vv) / 2
            part = _Table(d, reaction.xv, reaction.vx, -d)
            right -= part.apply(x)
            base = one + trace + (d * d + reaction.xv * reaction.vx).nonnegative()
        force = 4 * a
        size = self.dot(right, right).nonnegative() / (r * r)
        q = _radius_ratio(base, force, size)
        factor = (base + force / (q * (one + q))).sqrt()
        y = right.times(1 / factor)
        w = y - x.times(factor)
        if part is not None:
            w -= part.apply(y)
        return y, w

    def trials(self, x: _Vector, v: _Vector, *, endpoints: bool) -> _Trials:
        advance = self.endpoint_step if endpoints else self.step
        xm, vm = advance(x, v.times(-1))
        xmm, _ = advance(xm, vm)
        xp, vp = advance(x, v)
        xpp, vpp = advance(xp, vp)
        xppp, _ = advance(xpp, vpp)
        return _Trials(xmm, xm, x, xp, xpp, xppp)

    def power(self, trial: _Trials) -> _Wave:
        shapes = tuple(map(self.shape, trial))
        u = [shapes[j + 1] - shapes[j] for j in range(5)]
        # U is the change of the quadrupole on one step.
        left, wave, right = [u[i - 1] + u[i + 1] - u[i].times(2) for i in range(1, 4)]
        turn = left + right - wave.times(2)
        outward = self.g * wave.contract(wave).nonnegative()
        nearby = self.g * (u[1].contract(wave) - u[2].contract(left))
        return _Wave(turn, left, wave, outward, nearby)

    def read(self, limit: int, bits: int, *, endpoints: bool) -> Advance:
        x = _Vector(self.xx.integer(1), self.xx.integer(0))
        v = _Vector(x.b, x.a)
        trial = self.trials(x, v, endpoints=endpoints)
        power = self.power(trial)
        if endpoints:
            y, w = self.endpoint_step(x, v, power.turn.times(self.g))
            move = y - x - v
            change = w - v
            angular, angular_nearby = trial.endpoint_moment(power, self.g)
        else:
            y, _ = self.step(x, v, power.turn.times(self.g / 2))
            move = y - x - v
            change = move.times(2)
            angular, angular_nearby = trial.moment(power, self.g)
        scale = self.xx.scale
        # Retain the loss even when a weak orbit fits inside a small
        # drawing. The reference is the circular power at the radius bound.
        unit = scale**4 * (limit - 1) ** 5
        loss = min(unit, 32 * self.g.lo * self.mass.lo**3)
        if loss <= 0 or (
            max(
                limit * move.a.width() + move.b.width(),
                limit * change.a.width() + change.b.width(),
                power.outward.width(),
                power.nearby.width(),
                limit * angular.width(),
                limit * angular_nearby.width(),
            )
            * limit**3
            * unit
            > 2 * scale * loss
        ):
            raise RefineError
        balance = Reading(
            change.a.midpoint(),
            change.b.midpoint(),
            power.outward.midpoint(),
            power.nearby.midpoint(),
            angular.midpoint(),
            angular_nearby.midpoint(),
            bits,
        )
        return Advance(move.a.midpoint(), move.b.midpoint(), balance)


def _upper(ask: Compare, i: int) -> int:
    high = 1
    while ask(i, Fraction(high)) > 0:
        high *= 2
    return high


def _length(ask: Compare, i: int, high: int, scale: int) -> Band:
    lo, hi = 0, high * scale
    while lo <= hi:
        n = (lo + hi) // 2
        cmp = ask(i, Fraction(n, scale))
        if cmp == 0:
            return Band(scale, n, n)
        if cmp > 0:
            lo = n + 1
        else:
            hi = n - 1
    if not 0 <= hi < lo <= high * scale:
        raise ValueError("Inconsistent length comparisons")
    return Band(scale, hi, lo)


def update(ask: Compare, *, minimum_bits: int = 1) -> Reading:
    """Compare |x|, |v|, |x+v|, M1 and M2 to nonnegative rationals.

    Return -1, 0, 1 for less, equal, greater. The inputs are numbered
    from 0. M1, M2 are weak gravitational lengths, not laboratory masses.
    The position moves by v plus half the change of velocity. The precision
    parameter can require extra arithmetic for checks.
    """
    return _evaluate(ask, minimum_bits, endpoints=False).balance


def two_ends(ask: Compare, *, minimum_bits: int = 1) -> Advance:
    """Use the mean of the two squared shapes in the torque balance.

    The five inputs have the same meanings as in update. Add the
    position correction to x+v and the velocity correction to v.
    """
    return _evaluate(ask, minimum_bits, endpoints=True)


def _evaluate(ask: Compare, minimum_bits: int, *, endpoints: bool) -> Advance:
    if any(ask(i, Fraction(0)) <= 0 for i in (0, 3, 4)) or ask(1, Fraction(1)) >= 0:
        raise ValueError("Need positive strengths, separation and subluminal motion")
    bounds = tuple(_upper(ask, i) for i in range(5))
    limit = bounds[0] + 1
    bits = 1
    while True:
        if bits >= minimum_bits:
            try:
                r, v, w, m, n = (
                    _length(ask, i, b, 1 << bits) for i, b in enumerate(bounds)
                )
                g = m * n / (5 * (m + n))
                orbit = _Orbit(r * r, (w * w - r * r - v * v) / 2, v * v, m + n, g)
                return orbit.read(limit, bits, endpoints=endpoints)
            except RefineError:
                pass
        bits *= 2
