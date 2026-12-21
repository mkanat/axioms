# Repeating the moving-source checks

> **[Traditional physics and experiments](../README.md)** · The timings and
> angular shifts test particular prescriptions for a moving source.

[Six readings](../propagation/six_readings.md) ·
[The lag test](../propagation/moving_pull.md) ·
[Jupiter](../propagation/jupiter_motion.md) ·
[Sources](../verification.md#which-source-step-arrives)

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/moving_pull.md).
Use Python 3.13, NumPy 2.5.5, SciPy 1.18.1, jplephem 2.24 and pyerfa 2.0.1.5.
Only Jupiter needs the external data. From the directory containing
`moving_pull.md`, after the [downloads](#jupiter), run

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' moving_pull.md | python3 -
````

## Six readings

The [Lean file](../../checks/SixReadings.lean) checks the two projections,
positivity of the squared distance at a crossing, a change of endpoints, the two
answers in the rest frame, the squared denominator at the front and the example.
They are algebraic identities with the hypotheses shown. Run from
`space/lean/ReasonSpace` in the repository.

```sh
lake env lean ../../../physics/gravity/notes/checks/SixReadings.lean
```

The exact rational trials below take 27 possible source velocities and 27
receiver positions. Start at this mark and look backward until the change can
have reached us. Use the bracketing records. Compare with the formula in
laboratory positions, a change of labels by a rational boost and a description
of the same line by a longer segment.

```python
from fractions import Fraction as Q
from itertools import product


def plus(a, b):
    return tuple(x + y for x, y in zip(a, b, strict=True))


def times(c, a):
    return tuple(c * x for x in a)


def sub(a, b):
    return plus(a, times(-1, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def square(a, b):
    t, *w = sub(a, b)
    return t * t - dot(w, w)


def readings(A, B, P, Z):
    a, b, c = square(P, A), square(P, B), square(B, A)
    m, n, s = square(Z, A), square(Z, B), square(Z, P)
    assert c > 0
    p = (a - b + c) * Q(1, 2)
    q = (m - n - a + b) * Q(1, 2)
    return p * p / c - a, 2 * q * q / c - s


def at(t, x, y=0, z=0):
    return tuple(map(Q, (t, x, y, z)))


def boost(X):
    t, x, y, z = X
    return ((5 * t - 3 * x) / 4, (5 * x - 3 * t) / 4, y, z)


A, B = at(0, 0), at(1, Q(3, 5))
P, Z = at(2, Q(9, 5)), at(3, Q(9, 5))
assert readings(A, B, P, Z) == (Q(9, 16), Q(17, 8))
print("by hand", readings(A, B, P, Z))
trials = 0
for v in product([Q(-1, 3), Q(0), Q(1, 3)], repeat=3):
    V = (Q(1), *v)
    c = 1 - dot(v, v)
    for w in product([Q(-2), Q(1, 4), Q(5, 3)], repeat=3):
        P = (Q(0), *w)
        trip = at(1, Q(2, 3), Q(1, 3), Q(-1, 3))
        Z = plus(P, trip)
        lo = 0
        while square(P, times(-lo, V)) < 0:
            lo += 1
        A, B = times(-lo, V), times(1 - lo, V)
        assert square(P, A) >= 0 > square(P, B)
        den2 = dot(w, v) ** 2 + c * dot(w, w)
        proj = trip[0] - dot(v, trip[1:])
        expected = (den2 / c, 2 * proj**2 / c - trip[0] ** 2 + dot(trip[1:], trip[1:]))
        assert readings(A, B, P, Z) == expected
        assert readings(*map(boost, (A, B, P, Z))) == expected
        assert (
            readings(times(-lo - Q(4, 5), V), times(1 - lo + Q(7, 6), V), P, Z)
            == expected
        )
        trials += 1
print("three-dimensional trials", trials)
```

## Delayed direction

Use units of semimajor axis and inverse mean motion. Set the speed of the change
to $1/\beta$ in these units. At each point on an unperturbed ellipse solve the
two distinct travel equations by iteration. Subtract the ordinary instantaneous
acceleration. Integrate the work of the difference over one cycle using
uniformly spaced mean anomalies. The initial specific energy is $-1/2$ in these
units, so three times the energy increment gives the fractional period change to
first order in the perturbation. This calculation tests the delay expansion on
the given orbit.

```python
import numpy as np

period = 0.1022515592973 * 86400
q = 1.0714
axis = 1.415028603
beta = 2 * np.pi * axis * (1 + q) / period
ecc = 0.087777023
eta = q / (1 + q) ** 2


def prediction(s, e):
    return 12 * np.pi * eta * s * (1 - e**2 / 2) / (1 - e**2) ** 1.5


def norm(x):
    return np.sqrt((x * x).sum(axis=0))


def integral(s, e, N):
    M = 2 * np.pi * np.arange(N) / N

    def pos(mean):
        E = mean.copy()
        for j in range(9):
            E -= (E - e * np.sin(E) - mean) / (1 - e * np.cos(E))
        assert np.max(abs(E - e * np.sin(E) - mean)) < 4e-15
        co, si = np.cos(E), np.sin(E)
        g = np.sqrt(1 - e**2)
        return np.array([co - e, g * si]), np.array([-si, g * co]) / (1 - e * co)

    x, v = pos(M)
    a = x / norm(x) ** 3
    for f in [1 / (1 + q), q / (1 + q)]:
        lag = s * norm(x)
        for j in range(10):
            old, _ = pos(M - lag)
            link = f * x + (1 - f) * old
            lag = s * norm(link)
        assert np.max(abs(old - pos(M - lag)[0])) < 1e-14
        a -= f * link / norm(link) ** 3
    return 3 * 2 * np.pi * np.mean((a * v).sum(axis=0))


p = prediction(beta, ecc)
print(
    "orbit speed, inertia fraction, period change, seconds/turn",
    beta,
    eta,
    p,
    p * period,
)
print("versus the fitted decrease", p / (1.247782e-12), period * 1.247782e-12)
for e in [0, ecc, 0.6]:
    for speed in [beta, beta / 2, beta / 4]:
        ans = integral(speed, e, 4096)
        assert abs(ans - integral(speed, e, 512)) < 5e-14
        print("fractional error", e, speed, ans, ans / prediction(speed, e) - 1)
```

The leading estimate with the measured eccentricity at the projected speed is
0.0197761867. Integration gives 0.0197761938. Compare the sign and size with the
[pulsar measurements](../stars/pulse_and_light.md#use-the-observations).

## Jupiter

Download the
[JPL DE440s kernel](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp)
as `data/de440s.bsp` and the
[IERS radio catalog](https://datacenter.iers.org/products/reference-systems/celestial/icrf3/icrf3sx.txt)
as `data/icrf3sx.txt`. From the
[arXiv source archive](https://arxiv.org/src/astro-ph/0302294) of Fomalont and
Kopeikin take `Fomalont_fig4.ps` and `Fomalont_fig5.ps` into the working
directory. We read the plotting coordinates as text. There is no need to execute
either file. If a catalog or file changes, check the version before changing a
digest.

Use the four
[Jovian satellite orbits](https://ssd.jpl.nasa.gov/sats/elem/sep.html) in the
order Io, Europa, Ganymede and Callisto. Use the last for our reference strength
scale. For the geometry, estimate Universal Time from the Greenwich sidereal
hour and use the offset to Terrestrial Time as an approximation for the
ephemeris date. We ignore subsecond corrections, seasonal changes in sidereal
rate and motion of the radio sources. Use the same dates for the three radio
directions. The expansion uses the sine of a small angle for its size.

```python
from pathlib import Path
from hashlib import sha256
import numpy as np
from math import pi
import erfa
from jplephem.spk import SPK

de = Path("data/de440s.bsp")
icrf = Path("data/icrf3sx.txt")
assert (
    sha256(de.read_bytes()).hexdigest()
    == "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"
)
assert (
    sha256(icrf.read_bytes()).hexdigest()
    == "83abfa7c8ece43066cff93cd256e8744ecd46cdb4c1f6cde6ed4c411b0bab3bb"
)
spk = SPK.open(de)


def source(name):
    text = next(l for l in icrf.read_text().splitlines() if name in l)
    h, m, s, d, a, b = map(float, text[39:80].split())
    ra, dec = np.deg2rad([15 * (h + m / 60 + s / 3600), d + a / 60 + b / 3600])
    C, S = np.cos(ra), np.sin(ra)
    c, q = np.cos(dec), np.sin(dec)
    return np.array([c * C, c * S, q]), np.array([[-S, C, 0], [-q * C, -q * S, c]])


targets = [source(t) for t in ["0839+187", "0836+182", "0851+202"]]
K, project = targets[0]
light = 299792.458
day = 86400
micro = 180 / pi * 3600 * 1e6
GMs = []
for a, P in [
    (421800, 1.762732),
    (671100, 3.525463),
    (1070400, 7.155588),
    (1882700, 16.690440),
]:
    GMs.append((2 * pi / (P * day)) ** 2 * a**3)
print("Orbit scales", GMs)
M = GMs[-1] / light**2
print("source length in meters", 1000 * M)
assert 1.4095 < 1000 * M < 1.4097
ut = sum(erfa.cal2jd(2002, 9, 8))


def states(gst):
    start = erfa.gmst82(ut, 0) * 12 / pi
    offset = ((gst - start) % 24) / 24 / 1.00273790935
    td = offset + (erfa.dat(2002, 9, 8, 0) + 32.184) / day
    j, v = spk[0, 5].compute_and_differentiate(ut, td)
    e = spk[0, 3].compute(ut, td) + spk[3, 399].compute(ut, td)
    return j - e, v / (day * light)


def model(gst, i=0):
    rel, v = states(gst)
    k, pr = targets[i]
    r = np.linalg.norm(rel)
    d = -pr @ rel / r
    vel = pr @ v
    theta = np.linalg.norm(d)
    n = d / theta
    base = 4 * M * micro / (r * theta)
    along = base * vel / theta
    adjust = -2 * n * (along @ n)
    return np.array([r / light, theta * micro / 60e6, base, *n, *along, *adjust])


hours = 12.5 + np.arange(7)
print(ut, erfa.gmst82(ut, 0) * 12 / pi, K, project)
a = np.array([model(t) for t in hours])
print(a.round(3))
```

## Integrating along the ray

Here is a check of the small-angle calculation using the
[coasting field](../propagation/moving_pull.md#what-arrives-from-a-moving-source).
Use distances as light travel times and velocities in units of light speed. Let
$k$ point to the radio source, $w$ be the receiver position relative to the
planet at reception and $v$ the planet's barycentric velocity. Define

$$
B=(1-|v|^2)I+vv^{\mathsf T},\qquad
l=k+v,\qquad x(u)=w+lu .
$$

Follow the unperturbed ray backward a distance $u$. The denominator is
$\sqrt{x^{\mathsf T}Bx}$. The time part and both spatial parts of the
comparison, contracted with the light step $(1,-k)$, give the extra travel per
unit length $2M(1+k\cdot v)^2/(\sqrt{1-|v|^2}\sqrt{x^{\mathsf T}Bx})$.

Take the negative transverse gradient with respect to $w$ to get the change of
apparent direction from differences of arrival times. Write
$A=l^{\mathsf T}Bl=(1+k\cdot v)^2$, $u_0=-w^{\mathsf T}Bl/A$, $b=w+u_0l$,
$d=b^{\mathsf T}Bb$ and $r_B=\sqrt{w^{\mathsf T}Bw}$. The integral before
projection and the common prefactor is

$$
\int_0^\infty\frac{Bx(u)}{(x^{\mathsf T}Bx)^{3/2}}\,du
=B\left[
\frac b d\left(\frac{1}{\sqrt A}+\frac{u_0}{r_B}\right)
+\frac{l}{A r_B}
\right].
$$

Substituting $u=u_0+\sqrt{d/A}\tan\phi$ gives a separate numerical check. The
upper limit extrapolates constant motion. This idealizes a distant source with
negligible deflection from Jupiter far from closest passage. We use the result
to check a leading approximation. Other Solar System bodies, station motion,
plasma, the exact array baselines and the reduction of the images are outside
this calculation.

```python
def bending(gst, i=0, factor=1.0, return_integral=False):
    rel, v = states(gst)
    v = v * factor
    k, pr = targets[i]
    B = (1 - v @ v) * np.eye(3) + np.outer(v, v)
    w = -rel
    a = k + v
    aa = a @ B @ a
    assert abs(aa - (1 + k @ v) ** 2) < 1e-14
    s = -w @ B @ a / aa
    b = w + s * a
    dd = b @ B @ b
    r = np.sqrt(w @ B @ w)
    mult = 2 * M * micro * aa / np.sqrt(1 - v @ v)
    ang = mult * pr @ B @ (b / dd * (aa ** (-0.5) + s / r) + a / (aa * r))
    if return_integral:
        from scipy.integrate import quad_vec

        def integrand(theta):
            return (
                mult
                / np.sqrt(aa)
                / dd
                * (pr @ B @ (b * np.cos(theta) + a * np.sqrt(dd / aa) * np.sin(theta)))
            )

        val = quad_vec(
            integrand, -np.arctan(s * np.sqrt(aa / dd)), np.pi / 2, epsabs=1e-11
        )[0]
        assert abs(val - ang).max() < 1e-7
    return ang


def terms(gst):
    nodes = []
    for i, (k, pr) in enumerate(targets):
        static = bending(gst, i, 0)
        exact = bending(gst, i, 1, True) - static
        vals = model(gst, i)
        direct = vals[5:7]
        radial = vals[7:9]
        static0 = vals[2] * vals[3:5]
        nodes.append(
            (
                np.array(
                    [
                        direct,
                        radial,
                        exact,
                        direct + radial,
                        static0,
                        static,
                        exact - radial,
                    ]
                )
            )
            @ pr
            @ project.T
        )
    comb = np.array(nodes[0]) - 0.8 * nodes[1] - 0.2 * nodes[2]
    return np.stack((nodes[0], comb))


read = np.stack([terms(gst) for gst in hours])
for i, name in enumerate(
    [
        "along",
        "radial",
        "full difference",
        "first-order",
        "static0",
        "exact static",
        "minus radial",
    ]
):
    print(name, read[:, 1, i].round(2).tolist())
```

## Fourteen positions and ten station estimates

The central markers and vertical intervals are in the source drawing's units. In
the east panel 4538 to 7019 corresponds to 0 to 100 microarcseconds. In the
north panel 2535 to 3900 is the same increment. Use the intact end of the bar
when the other end is clipped. The last block checks these transcriptions
directly against the command stream.

For predicted vector $y$ and data $z$ with diagonal weights $W$, the scale
estimate is $y^{\mathsf T}Wz/(y^{\mathsf T}Wy)$. Its nominal error is
$1/\sqrt{y^{\mathsf T}Wy}$. In `evaluate` the first three columns are squared
errors for a zero, unit or fitted shift. The last three give the fitted scale,
its nominal error and their ratio. `model 1 0` is the velocity term for all
three sources together after the radial contribution was removed. `model 1 2`
retains **both** velocity effects from the integration relative to the static
case. `model 1 6` subtracts the leading radial velocity term from that result.

```python
z1, z2 = 4538, 2535
e1, e2 = (7019 - z1) / 100, (3900 - z2) / 100
east = [5080, 4955, 6300, 5380, 5539, 6173, 6177]
north = [1983, 2569, 1630, 2892, 3218, 2568, 1473]
ee = [5899 - 5080, 521, 496, 372, 471.5, 620.5, 744.5]
en = [2884 - 1983, 573.5, 2176 - 1630, 409.5, 518.5, 682.5, 2292 - 1473]
origin = np.array([z1, z2])
units = np.array([e1, e2])
obs = (np.array([east, north]).T - origin) / units
err = np.array([ee, en]).T / units
fig = (
    np.array(
        [
            [5527, 5625, 5704, 5752, 5762, 5726, 5656],
            [2392, 2378, 2367, 2360, 2359, 2364, 2374],
        ]
    ).T
    - origin
) / units
print("fig5", np.c_[obs, err, fig].round(2))


def evaluate(forecast):
    w = 1 / err**2
    z = (forecast * obs * w).sum()
    n2 = (forecast**2 * w).sum()
    k = z / n2
    s = n2 ** (-0.5)
    score = lambda x: np.sum((obs - x) ** 2 * w)
    return np.round([score(0), score(forecast), score(k * forecast), k, s, k / s], 4)


print("diag", evaluate(fig))
for j in [0, 1]:
    for i in [0, 2, 3, 6]:
        print("model", j, i, evaluate(read[:, j, i]))
out, errs = (
    np.array([-0.02, -0.20, 0.52, -0.45, 0.30, -0.09, -0.37, 0.14, -0.82, 1.94]),
    np.array([0.25, 0.34, 0.38, 0.42, 0.44, 0.52, 0.53, 0.62, 0.85, 1.60]),
)
print(
    "stations",
    np.average(out, weights=1 / errs**2),
    np.sum(1 / errs**2) ** (-0.5),
    np.sum((out / errs) ** 2),
    np.sum(((1 + out) / errs) ** 2),
)
```

With two arbitrary offsets subtract the weighted mean in each coordinate from
both the data and predictions. `centered_fit` prints scale and error first, then
the three squared discrepancies. We also move the times, vary the satellite and
assess subtraction of a mean for the comparison days. The last operation is a
sensitivity test because we do not know the full weights and reduction for those
observations.

```python
def centered_fit(curve):
    weights = err**-2
    ctr = lambda v: v - np.average(v, axis=0, weights=weights)
    u = ctr(curve)
    y = ctr(obs)
    size = np.sum(weights * u * u)
    peak = np.sum(weights * y * u) / size
    sc = lambda f: np.sum(weights * (y - u * f) ** 2)
    return np.array([peak, size ** (-0.5), sc(0), sc(1), sc(peak)])


at = read[:, 1, 0]
for pred in [at, fig, read[:, 1, 2], read[:, 1, 6]]:
    print("free offsets", centered_fit(pred).round(4))
for direction in (0, 1):
    m = np.zeros_like(at)
    m[:, direction] = at[:, direction]
    print("one coordinate", direction, evaluate(m))
theta = np.linspace(12, 19, 141)
sh = np.stack([model(t) for t in theta])
print("closest", theta[sh[:, 1].argmin()], sh[sh[:, 1].argmin()])
print("max discrepancy", abs(fig - at).max(), abs(read[:, 1, 2] - read[:, 1, 3]).max())
print("weights of calibrators", abs(read[:, 0, 0] - read[:, 1, 0]).max())
for dt in [-1, -0.5, 0.5, 1]:
    shifted = np.array([terms(t + dt)[1, 0] for t in hours])
    print("change in time", dt, evaluate(shifted))
for m in GMs:
    print("orbit", m, evaluate(m / GMs[-1] * at))
print("max order", abs(read[:, 1, 6] - read[:, 1, 0]).max())


def reference_days():
    global ut
    start = ut
    test = []
    for offset in [-4, -1, 1, 4]:
        ut = start + offset
        trial = np.array([terms(t)[1, 0] for t in hours])
        test.append(trial)
        print("reference", offset, np.max(abs(trial)))
    ut = start
    correction = np.mean(test, axis=0)
    print("comparison days", correction.round(2), evaluate(at - correction))


reference_days()


def points(name="Fomalont_fig5.ps"):
    from re import findall, search

    path = Path(name)
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "1905cfb0a4d8c725e8eb06fbebba4a6cecec2b350ad2426d6480ad82b30f6bf3"
    )
    rows = path.read_text(encoding="latin1").splitlines()
    out = []
    delta = []
    for j, row in enumerate(rows):
        dot = search(r"(\d+) (\d+) M17$", row.strip())
        if not dot:
            continue
        x, y = map(int, dot.groups())
        span = search(rf"0 (\d+) {x} (\d+) L", rows[j + 1])
        h, base = map(int, span.groups())
        bounds = [y - base, base + h - y]
        if base in (4289, 1170):
            error = bounds[1]
        else:
            error = h / 2
        out.append(y)
        delta.append(error)
    curve = []
    for j in (435, 540):
        xs = [int(n) for n in findall(r"-?\d+ (-?\d+) (?:C|\d+ \d+ L)", rows[j - 1])]
        y0 = int(search(r"2625 (\d+) L", rows[j - 1]).group(1))
        curve.append(y0 + np.cumsum([0, *xs]))
    return (
        np.array(out).reshape(2, 7).T,
        np.array(delta).reshape(2, 7).T,
        np.array(curve).T,
    )


samples, spread, stored = points()
print("Verified 14 points, intervals and curve values")
assert np.max(abs(((samples - origin) / units) - obs)) < 1e-12
assert np.max(abs((spread / units) - err)) < 1e-12
assert np.max(abs((stored - origin) / units - fig)) < 1e-12
```

## How much can rounding change a ray?

Use the
[finite receiver Rule](../propagation/twice_the_track.md#finish-in-finitely-many-decisions)
on an unperturbed light path with a coasting source. The bounds below apply to
the part linear in source strength. They concern rounding of each contribution
on this path. We don't bound errors in the input geometry, neglected field terms
or feedback from a perturbed trajectory.

First check the smooth formula. To take the arrival-time gradient at fixed
reception date, project the negative of the receiver's $\boldsymbol K+C(1)-C(0)$
transverse to the ray, then multiply by strength. The end readings restore the
gradient from the change of velocity. The date derivative parallel to the ray
drops out. Keep these end readings exact for this check. For a coasting source
all intermediate front terms cancel.

Set $x=-\text{rel}$ from the receiver geometry above, $a=k+v$ and
$H=B/(1-|v|^2)$. The
[two ends of the triangle](../propagation/twice_the_track.md#use-the-same-triangle)
give, with $R^2=x^{\mathsf T}Hx$, $D^2=a^{\mathsf T}Ha$,

$$
\int_0^\infty\frac{H(x+ta)}{((x+ta)^{\mathsf T}H(x+ta))^{3/2}}\,dt
=\frac{H(x/R+a/D)}{RD+x^{\mathsf T}Ha}.
$$

Indeed the common factor $A_f$ for a finite length $t$ is
$t/[R R(t)+x^{\mathsf T}H(x+ta)]$. Divide through by $t$ and take the limit. In
both integrals here the variable is the distance **back up** the incoming ray.
The difference from `bending` was below $2\times10^{-10}$ microarcseconds in
norm on 42 paths. This is a numerical comparison of formulas.

### Bound all the pieces at once

Measure distances in signal gaps. Let $b$ now mean the smallest **Euclidean**
distance to the source line on the extended path. Use $b>2$ and $|v|\le1/3$. If
mark $j$ starts a receiving step, the separation is

$$
r_j=\sqrt{b^2+V^2(j-j_*)^2},\qquad V=|k+v|\ge2/3 .
$$

At most one source step is active at the start. For any additional start that
arrives during the trial, its distance to the initial receiver minus its age
belongs to $(0,2]$. Each later source mark increases that difference by at least
$2/3$. At most three additional starts qualify. For each qualifying step of age
$d$ the separation obeys $r_j\le d+2+d|v|\le2(d+1)$. Thus all its rounding
errors together on receiving step $j$ cost at most $32M/r_j^3$ in each of
velocity, displacement and phase divided by the phase rate.

Bound the sum on each side of closest approach by its first term plus the
integral of the decreasing curve. The [Lean proof](../../checks/Receive.lean)
instead telescopes the differences of $x/\sqrt{b^2+x^2}$ for consecutive
longitudinal distances $x$. For **any finite span** the total for one ray is at
most

$$
32M\left(\frac{2}{b^3}+\frac{2}{Vb^2}\right)
\le \frac{4M}{b}\left(\frac{16}{b^2}+\frac{24}{b}\right).
$$

A velocity bound on a fixed path bounds the sum of the changes of direction with
the end readings restored as above. To check its size take a signal gap of one
meter. This is a trial scale. For the difference between moving and static with
both calibration sources, the bound is below 0.000059 microarcseconds. Taking
differences between telescopes requires a separate check. A small error at a
point alone doesn't bound its derivative.

```python
def triangle(gst, i, factor):
    rel, v = states(gst)
    v *= factor
    k, pr = targets[i]
    x = -rel
    a = k + v
    c0 = 1 - v @ v
    H = np.eye(3) + np.outer(v, v) / c0
    R = np.sqrt(x @ H @ x)
    D = np.sqrt(a @ H @ a)
    E = 2 * (1 + k @ v) ** 2 / c0
    assert x @ H @ a < 0
    closest = x - a * (x @ H @ a) / D**2
    denom = D**2 * (closest @ H @ closest) / (R * D - x @ H @ a)
    integral = H @ (x / R + a / D) / denom
    slope = M * micro * E * pr @ integral
    # Independent Euclidean minimum, in meters.
    b = 1000 * np.linalg.norm(x - a * ((x @ a) / (a @ a)))
    assert np.linalg.norm(v) <= 1 / 3
    bound = 4 * (1000 * M) * micro / b * (16 / b**2 + 24 / b)
    return np.linalg.norm(slope - bending(gst, i, factor)), b, bound


trial = np.array(
    [[[triangle(t, i, f) for f in (0, 1)] for i in range(3)] for t in hours]
)
difference = trial[:, :, :, 0].max()
separation = trial[:, :, :, 1].min()
ceiling = trial[:, :, :, 2].sum(axis=2) @ np.array([1.0, 0.8, 0.2])
print("42 rays", difference, separation, ceiling)
print("max", ceiling.max())
assert difference < 2e-9 and separation > 9.75e8 and ceiling.max() < 5.89e-5
```

## Compare the radio phases

Use the ten points in
[Figure 4](https://arxiv.org/pdf/astro-ph/0302294#page=14). Read horizontal
coordinates 2100 to 9449 as hours 13 to 19. The phase origin is 3900, one turn
is about 29,240 plot units and the error is half the full height. Interpolate
the published curve for omitting the motion term. Its height $p_0$ minus the
plotted residual $r$ gives our target $p_0-r$. This expresses how much phase the
removed effect must supply in that reduction. A positive entry means the
predicted residual increases when the effect is removed.

Use the approximate locations in
[NRAO's 2002 manual, Table 1](https://library.nrao.edu/public/pubs/obsstat/VLBAOS_0204.pdf#page=5),
with the WGS84 ellipsoid. The lengths come out to 7,503 and 4,970 km, close to
the listed 7,500 and 4,970. Rotate by Greenwich sidereal hour. Ignore changes in
orientation of the pole, site motion, Earth motion between receptions, plasma
and the separate observation times of the three sources. These approximations
won't reproduce the team's full delay model.

**Calculate two trips.** Let $s$ be a station's vector from the center of Earth,
in kilometers. Relative to reception at the center, the incoming plane wave
arrives a distance $-s\cdot k$ later in light travel units. Thus the station's
separation from the moving planet in the same approximation is
$x=s-\text{rel}+v(s\cdot k)$. Set

$$
J(x)=D\sqrt{x^{\mathsf T}Hx}+x^{\mathsf T}Ha,\qquad
Q(x)=\frac{J(x)}{J(x+La)} .
$$

The previous integral of the **phase** from a distance $L$ gives the path excess
$-2MD\log Q(x)$. This follows by differentiating $\log J(x+ta)$ and using
$E=2D^2$. To subtract the two station delays take the logarithm of
$Q(x_\mathrm{MK})/Q(x_\mathrm{other})$. For an infinitely long ray the
denominators in the ratio cancel in the limit. To evaluate $J$ near a
cancellation, multiply by its conjugate and use the perpendicular part in $H$.

Calculate the static difference minus the moving one. Subtract the projection of
the [linear radial term](../propagation/jupiter_motion.md#use-the-motion) used
in the earlier split. Apply the reference-source weights, divide by the
wavelength at 8.45 GHz and compare with $p_0-r$. This is an estimate of the part
left by the observers' subtraction. We can't recover their full subtraction from
a figure.

The calculation labeled `hour` uses the central hours and distant-source limit
on September 8. Replacing both station paths by a single direction times the
baseline changes the estimate by less than 0.00017 turns. The calculation
labeled `averaged` takes 12 equally spaced midpoints within each hour and
subtracts the average on September 4, 7, 9 and 12. Use a finite length of four
billion km. Halving it, doubling it and taking the limit all change the modeled
difference by less than $10^{-11}$ turns in this arithmetic. That's a check on
the cutoff in this coasting model. It doesn't test the accuracy of coasting.

### Could the finite Rule make a visible difference?

Test a gap of one micrometer so the radio wave has many marks per cycle. For all
the sampled station paths, including the reference days, $b$ exceeds
$9\times10^{14}$ gaps. Use the [bound](#bound-all-the-pieces-at-once) on **phase
divided by phase rate**. Multiply by 16 for two stations, the absolute weight
sum of two across sources, static and moving, and subtraction of the mean of the
comparison days. The rounding allowance for their combined gravitational phase
is below $8\times10^{-26}$ turns. This bound on a specified finite Rule comes
from summing errors. We didn't simulate trillions of ticks. Nor is it the
accuracy of the floating-point calculation below.

The
[calculation that carries the velocity forward](../propagation/twice_the_track.md#repeat-the-calculation-for-a-light-ray)
involves $N=4\times10^{18}$ steps on the finite flight. The same sum bounds the
initial speed error since that error uses just the contribution already active
at the first mark. Thus we can allow twice the sum for the velocity, and $2N$
times the sum for the error in distance traveled. Even after allowing again for
the direct phase error, the two ways of computing the effect agree to within
$6.1\times10^{-7}$ turns on these trials. This uses the same starting direction
and first-order propagation on the same straight ray.

Sampling itself is a different issue. A whole gap corresponds to
$2.82\times10^{-5}$ turns. Even allowing that much on each of the combined terms
costs less than 0.00046 turns. This is a sensitivity check on recording an
arrival within one tick. The smallest error bar is about 0.012 turns. These
comparisons don't set the duration of the tick.

`score_phase` reports two sums of squared discrepancies in error units, for no
signal and for the predicted signal, then the fitted multiplier and its formal
error. The last columns after centering allow an arbitrary offset for each
baseline.

```python
def phase_points(path=Path("Fomalont_fig4.ps")):
    from re import findall, fullmatch, search

    assert (
        sha256(path.read_bytes()).hexdigest()
        == "b45de1d25f19d82e5312c0097f93328ce7847a85c7242a4a44081fc0ff00d8ac"
    )
    rows = path.read_text(encoding="latin1").splitlines()
    curves = []
    # Each magenta curve starts with a displacement and the origin,
    # followed by the remaining horizontal and vertical increments.
    for j in (757, 1105):
        part = " ".join(rows[j - 1 : j + 4])
        dx, dy, x, y = map(
            int, search(r"setrgbcolor (\d+) (\d+) (\d+) (\d+) L", part).groups()
        )
        line = [(x, y), (x + dx, y + dy)]
        for a, b in findall(r"(\d+) (-?\d+) C", part):
            line.append((line[-1][0] + int(a), line[-1][1] + int(b)))
        assert line[-1][0] == 9449
        curves.append(np.array(line).T)
    results = []
    for j, row in enumerate(rows):
        dot = fullmatch(r"(\d+) (\d+) M17", row.strip())
        if not dot:
            continue
        x, y = map(int, dot.groups())
        telescope = int(j >= 900)
        h, top = map(int, search(rf"0 -(\d+) {x} (\d+) L", rows[j + 1]).groups())
        assert abs(y - top + h / 2) <= 1
        hour = 13 + round(12 * (x - 2100) / 7349) / 2
        assert abs(2100 + 7349 * (hour - 13) / 6 - x) <= 1
        results.append(
            [
                telescope,
                hour,
                (y - 3900) / 29240,
                h / 58480,
                (np.interp(x, *curves[telescope]) - 3900) / 29240,
            ]
        )
    return np.array(results)


def station(north, west, alt):
    def radians(d, m, s):
        return np.deg2rad(d + m / 60 + s / 3600)

    return erfa.gd2gc(1, -radians(*west), radians(*north), alt) / 1000


hawaii = station((19, 48, 15.85), (155, 27, 28.95), 3720)
baselines = np.array(
    [
        station((42, 56, 0.96), (71, 59, 11.69), 309) - hawaii,
        station((35, 46, 30.33), (106, 14, 42.01), 1967) - hawaii,
    ]
)
print("lengths", np.linalg.norm(baselines, axis=1))
freq = 8.45e9


def sky_baseline(i, t):
    return erfa.rz(-t * pi / 12, np.eye(3)) @ baselines[i]


def delay(t, j, left, right, motion, length):
    rel, v = states(t)
    k = targets[j][0]
    v = v * motion
    f = 1 - v @ v
    H = np.eye(3) + np.outer(v, v) / f
    u = k + v
    D = np.sqrt(u @ H @ u)
    assert np.linalg.norm(v) < 1 / 3 and abs(D**2 - (1 + k @ v) ** 2 / f) < 1e-14

    def ratio(site):
        x = site - rel + v * (site @ k)
        b = x - u * ((x @ u) / (u @ u))
        assert np.linalg.norm(b) > 900000  # km, Euclidean minimum
        p = x @ H @ u
        near = x - u * (p / D**2)
        assert p < 0
        first = (near @ H @ near) * D**2 / (D * np.sqrt(x @ H @ x) - p)
        if length is None:
            return first
        a = x + length * u
        return first / (D * np.sqrt(a @ H @ a) + a @ H @ u)

    return 2 * M * D * np.log(ratio(right) / ratio(left))


def projected(i, t, version):
    base = sky_baseline(i, t)
    right = erfa.rz(-t * pi / 12, np.eye(3)) @ hawaii
    left = right + base
    r = []
    for j, (_, pr) in enumerate(targets):
        radial = base @ pr.T @ model(t, j)[7:9] / micro
        if version == "gradient":
            change = base @ pr.T @ (bending(t, j) - bending(t, j, 0)) / micro
        else:
            change = delay(t, j, left, right, 0, version) - delay(
                t, j, left, right, 1, version
            )
        r.append(change - radial)
    return np.array([1, -0.8, -0.2]) @ r * freq / light


ph = phase_points()
assert ph.shape == (10, 5)


def project_phase(version, offset=0, samples=1):
    global ut
    start = ut
    ut += offset
    try:
        return np.array(
            [
                np.mean(
                    [
                        projected(int(i), t + (k + 0.5) / samples - 0.5, version)
                        for k in range(samples)
                    ]
                )
                for i, t in ph[:, :2]
            ]
        )
    finally:
        ut = start


def score_phase(p, adjust=False):
    delta = ph[:, 4] - ph[:, 2]
    sigma = ph[:, 3]
    if adjust:

        def centered(x):
            r = x.reshape(2, 5)
            return (
                r - np.average(r, axis=1, weights=sigma.reshape(2, 5) ** -2)[:, None]
            ).ravel()

        delta, p = map(centered, (delta, p))
    u = 1 / sigma**2
    m = ((p * delta) @ u) / ((p * p) @ u)
    s = 1 / np.sqrt((p * p) @ u)
    return np.array([(delta**2) @ u, ((delta - p) ** 2) @ u, m, s])


def average(version):
    core = project_phase(version, samples=12)
    dates = [project_phase(version, off, 12) for off in (-4, -1, 1, 4)]
    return core - np.mean(dates, axis=0)


p = project_phase(None)
avg = average(4e9)
print("angles v. two paths", abs(p - project_phase("gradient")).max())
for row in np.column_stack([ph, p, avg, ph[:, 4] - ph[:, 2]]):
    print(*row.round(5))
for label, q in [("published", ph[:, 4]), ("hour", p), ("averaged", avg)]:
    print(
        label,
        abs(ph[:, 4] - q).max().round(6),
        score_phase(q).round(4),
        score_phase(q, True).round(4),
    )
for length in (2e9, 8e9, None):
    print("extent", length, np.max(abs(avg - average(length))))

gaps = 9e8 / 1e-6
phase_err = 16 * 32 * (1000 * M) * (2 / gaps**3 + 3 / gaps**2) * freq / (1000 * light)
print("approximation, turns", phase_err, "one gap, turns", 1e-6 * freq / (1000 * light))
assert np.allclose(score_phase(avg), [51.6916, 9.1828, 1.0639, 0.1629], atol=0.0001)
assert np.allclose(
    score_phase(avg, True), [7.8678, 8.8931, -1.0634, 1.7463], atol=0.0001
)
assert np.max(abs(p - project_phase("gradient"))) < 0.00017
assert np.min(ph[:, 3]) > 0.012 and phase_err < 8e-26
assert (2 * 4 * 10**18 + 1) * phase_err < 6.1e-7
```
