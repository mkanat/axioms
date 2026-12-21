# Checking the orbit calculations

[Gravity](../../README.md) · [Early Rules of attraction](README.md) ·
[What failed](../README.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Run each block independently with Python 3. The first uses published timing
parameters. The other two work in counts, ruler gaps and ticks, with
illustrative starting orbits. Their checks concern the derivations. They do not
reproduce any fit to pulsar observations.

## Comparing the timing measurements

The [timing table](recorded_positions.md#a-test-without-a-time-calibration)
gives the period in days, the eccentricity, and the absolute value of the
corrected period derivative in units of one part in a trillion. The common
scales cancel. The other inputs come from
[Will, Table 8](https://arxiv.org/pdf/1403.7377#page=73) and
[Kramer et al., Table IV](https://arxiv.org/pdf/2112.06795#page=20).

```python
# Each tuple contains period, eccentricity, and rate of period loss.
double = (0.1022515592973, 0.087777023, 1.247752)
hulse_taylor = (0.322997448911, 0.6171334, 2.396)
j1738 = (0.354790739872, 3.4e-7, 0.026)
print("Arcseconds per orbit", 16.899323 * double[0] * 3600 / 365.25)


def score(system, shape):
    period, e, _ = system
    return shape(e) / (period * (1 - e**2)**2.5)


for a, b in [(double, hulse_taylor), (j1738, double)]:
    print("Observed", a[2] / b[2])
    for shape in (lambda e: e**2, lambda e: 1 + 2 * e**2):
        print("Predicted", score(a, shape) / score(b, shape))

print("Before kinematic corrections", 1.247920 / 2.423)
print("J1738 circularization in orbits", 1.5 * j1738[1]**2 / (j1738[2] * 1e-12))
```

## Using the present positions

The [turning-point argument](turning_points.md) compares the zeros of two
recurrences. This program evaluates both identities on the actual tick sequence.
It measures the direction at interpolated extrema and checks the hypotheses of
the proof. We run it for both $N/(1+r^2)$ and $N/r^2$ in ruler gaps. Complex
numbers represent points in a plane. The printed columns are count, starting
circular radius, ratio of largest to smallest radius, mean angular drift in
degrees per radial cycle and largest drift. All the drifts should be negative.

```python
from math import acos, atan2, ceil, degrees, pi, sin, sqrt, tau


def cross(x, y):
    return x.real * y.imag - x.imag * y.real


def simulate(radius, number, perturbation, offset, cycles=12):
    """Use two initial readings at a perturbed radius and the circular areal rate.

    The step angle is chosen to preserve the original areal rate. No physical
    quantities are put into the map. Complex numbers represent points in a plane.
    """
    strength = number / (radius * (offset + radius**2))
    angle = acos(1 - strength / 2)
    launch = radius * (1 + perturbation)
    turn = sin(angle) / (1 + perturbation) ** 2
    x0 = launch + 0j
    x1 = launch * complex(sqrt(1 - turn * turn), turn)
    orbit = [x0, x1]
    for _ in range(ceil((cycles + 2) * tau / angle)):
        current = orbit[-1]
        r = abs(current)
        orbit.append(2 * current - orbit[-2] - number * current / (r * (offset + r * r)))
    return orbit


def measurements(orbit, number, offset):
    """Check identities and use zeros of the interpolated change of squared radius."""
    s = [abs(z) ** 2 for z in orbit]
    f = [number / (sqrt(u) * (offset + u)) for u in s]
    b = [2 - x for x in f]
    d = [t - u for t, u in zip(s[1:], s)]
    m = [v + w for v, w in zip(orbit[1:], orbit)]
    ell = cross(orbit[0], orbit[1])
    assert max(abs(cross(x, y) / ell - 1) for x, y in zip(orbit, orbit[1:])) < 1e-8
    assert all(0 < atan2((y/x).imag, (y/x).real) <= pi/6
               for x, y in zip(orbit, orbit[1:]))
    assert max(f) < 2 / 3 and max(f) / min(f) < 2
    for i in range(1, len(d) - 1):
        left = (d[i - 1] + d[i]) / b[i] + (d[i] + d[i + 1]) / b[i + 1]
        right = b[i + 1] * s[i + 1] - b[i] * s[i]
        assert abs(left - right) < 1e-12 * max(s[i], s[i + 1])
        middle = (m[i - 1] + m[i]) / (b[i] + 2) + (m[i] + m[i + 1]) / (b[i + 1] + 2)
        assert abs(middle - m[i]) < 1e-12 * abs(m[i])
    angle = 0.0
    extremes = []
    for i in range(1, len(d)):
        # atan2 of v/u is the directed angle from u to v.
        turn = m[i] / m[i - 1]
        step = atan2(turn.imag, turn.real)
        assert 0 < step < pi / 2
        if d[i - 1] * d[i] < 0 or d[i - 1] == 0:
            t = d[i - 1] / (d[i - 1] - d[i])
            root = 1 + t * (turn - 1)
            extremes.append((angle + atan2(root.imag, root.real), d[i] > 0))
        angle += step
    assert len(extremes) > 4
    halves = [z[0] - y[0] for y, z in zip(extremes, extremes[1:])]
    assert max(halves) < pi
    peri = [a for a, start in extremes if start]
    shifts = [degrees(n - p - tau) for p, n in zip(peri, peri[1:])]
    return sqrt(max(s) / min(s)), sum(shifts) / len(shifts), max(shifts)


for label, offset in [("Present projection", 1), ("Inverse square", 0)]:
    print(label)
    for count, radius in [(2, 3), (2, 20), (2, 100), (2000, 100), (2000000, 240)]:
        orbit = simulate(radius, count, 0.08, offset)
        span, mean, largest = measurements(orbit, count, offset)
        assert span < 1.25 and largest < 0
        print(count, radius, span, mean, largest)
```

## Using the previous positions

For [the recorded pair](recorded_positions.md), the program prints the simulated
forward drift divided by its leading estimate, then the simulated period loss
divided by its leading estimate. For
[the Rule that applies the fraction after continuing the step](equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first)
it prints just the period loss ratio. In both calculations the ratios approach
one in the examples as the approximation improves.

The code starts close to a minimum of separation by centering the radial step
and giving the transverse step the leading areal rate. It locates successive
minima by interpolation over three samples. The periods in the last two cases
are about 20,000 and 199,000 ticks. We choose the illustrative counts so the
fractional rounding error is smaller than the drag correction. No count is
inferred from gravity data.

```python
from math import atan2, ceil, pi, sqrt, tau


def cross(x, y):
    return x.real * y.imag - x.imag * y.real


def orbit(rule, n, a, e, cycles=3):
    p = a * (1 - e**2)
    period = tau * a * sqrt(a / n)
    area = sqrt(n * p)
    r = a * (1 - e)
    x = complex(r)

    def fraction(r):
        parts = max(2, ceil(r))
        return n / (parts * (1 + parts**2))

    if rule == "records":
        initial = n * (1 + (area / r) ** 2) / (1 + r**2)
    elif rule == "continue":
        initial = r * fraction(r)
    else:
        raise ValueError(rule)
    step = complex(initial / 2, area / r)
    before = abs(x - step)
    minima = []
    for i in range(ceil((cycles + 1) * period)):
        left = x - step
        area = cross(x, step)
        if rule == "records":
            f = n * (1 + (area / r) ** 2) / (1 + before**2)
            step -= x * (f / r)
            expected = area
        else:
            b = fraction(r)
            step -= b * (x + step)
            expected = (1 - b) * area
        assert abs(cross(x, step) / expected - 1) < 1e-10
        right = x + step
        after = abs(right)
        if before > r <= after:
            # Quadratic interpolation at a local minimum of radius.
            t = (before - after) / (2 * ((before - r) + (after - r)))
            y = x + t * (right - left) / 2
            y += t**2 * ((right - x) + (left - x)) / 2
            minima.append((i + t, atan2(y.imag, y.real) / tau))
            if len(minima) == cycles + 1:
                break
        x, before, r = right, r, after
    assert len(minima) == cycles + 1
    intervals = [q[0] - p0[0] for p0, q in zip(minima, minima[1:])]
    pdot = (intervals[-1] / intervals[0] - 1) / (cycles - 1)
    shape = e**2 if rule == "records" else 1 + 2 * e**2
    leading = -12 * pi**2 * shape / (period * (1 - e**2) ** 2.5)
    if rule == "records":
        # No wrap of the minimum directions in these short runs.
        k = (minima[-1][1] - minima[0][1]) / cycles
        return k / (n / p), pdot / leading
    return pdot / leading


for e in (0.08778, 0.617):
    for a in (400, 1600):
        print("records", e, a, orbit("records", 2, a, e))
    for a in (10**6, 10**8):
        print("continue", e, a, orbit("continue", a**2 // 10, a, e))
```
