# Checking the orbit calculations

> **[Traditional physics and experiments](../README.md)** · These calculations
> use measured or reconstructed astronomical inputs and a chosen dynamical
> model.

[Gravity](../../../README.md) ·
[Early Rules of attraction](../../topics/early_rules.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

For [Venus and Mars](#which-pairs-get-through) use the last block with the
linked images and data. Run the first three blocks independently with Python 3.
They check the comparisons with pulsar timing and illustrative orbits. They do
not reproduce any fit to pulse arrivals.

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
[the Rule that applies the fraction after continuing the step](../../rules/equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first)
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

## Which pairs get through?

For the [planetary test](existing_experiments.md#can-one-planet-screen-another)
use ten groups consisting of the Sun, the eight planetary systems and the Pluto
system. Include the Moon with Earth. Take the arithmetic mean of the individual
material positions in a group, just as in
[the original paper](../../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have).
Use one fixed orientation and length scale from tick to tick.

Take rightward to mean the direction of $(1,-24,-12)$ in the equatorial axes of
the JPL file. Let $e$ be its unit vector. We searched dates and directions in
the fitted orbits to find a case where there would be a large difference. In
particular we looked for two planets whose allowed pulls have opposite signs
along one direction. We chose the intervals after checking the coverage of the
camera. These are exploratory measurements.

Here are the **assumed regions** at each tick. Take the nearest three-hour node
in the program below. Throughout that node's interval put each member of a group
within a ball around the corresponding DE440s reference position at the node.

| Group                                          | Radius of allowed ball in astronomical units |
| ---------------------------------------------- | -------------------------------------------: |
| Sun and Earth system, each                     |                                         0.02 |
| Mercury                                        |                                        0.003 |
| Venus                                          |                                        0.004 |
| Mars system                                    |                                         0.05 |
| Each of the four giant planets with its system |                                          0.2 |
| Pluto system                                   |                                         0.03 |

The balls allow for both physical extent and motion away from a reference
position. Assigning them for **the whole interval** is a hypothesis. The photos
alone give no such bound on every intermediate position. These are bounds to
test a proposal. None enters the force Rule.

For any two balls take the center distance plus and minus the sum of radii as
upper and lower limits. If $e$ gives the desired sign even allowing for the
radii, keep that sign. Otherwise find a third group such that both upper limits
on the two shorter distances are strictly below the lower limit on the long one.
Here is every case requiring the second test.

| Target | Other group | Intervening group for the full interval |
| ------ | ----------- | --------------------------------------- |
| Venus  | Sun         | Mercury                                 |
| Venus  | Earth       | Sun                                     |
| Venus  | Saturn      | Mars                                    |
| Mars   | Earth       | Mercury                                 |
| Mars   | Jupiter     | Earth                                   |
| Mars   | Uranus      | Jupiter                                 |
| Mars   | Neptune     | Uranus                                  |
| Mars   | Pluto       | Jupiter                                 |

The smallest remaining distance margin for an intervening group is over 0.14
astronomical units. The smallest remaining margin for a direct sign is over
0.0013, for Mercury pulling Venus. These margins already allow for the balls.

## How many halvings suffice?

Fix one receiving Entity. For a screened group list its members in increasing
order of distance from the receiver. Put ties together. Let $B$ bound the size
of any tie, counting a lone member as one. Every member of a strictly earlier
distance group counts against the later pair. We used here that the diameter of
the source group is less than its distance from the receiver, checked for each
of the eight rows.

Let $K$ be the number of Entities in the intervening group. In distance group
$j$, starting with zero, there must be at least $K+j$ halvings after the initial
quarter. With $L=100$ astronomical units bounding every separation in the test,
the sum of the magnitudes of the changes of step from this source is at most

$$
\sum_{j=0}^{m-1}\frac{BL}{2^{2+K+j}}
\le \frac{BL}{2^{1+K}} .
$$

The receiver needn't perform this estimate. It is a bound on the finite
contributions to the original Rule. The same upper limit holds on averaging over
all members of the receiving group.

Use $B\,2^{-K}\le 2^{-400}$ in each screened case. For example $400$ intervening
Entities suffice with no ties. With up to $2^{100}$ tied at an exact distance,
$500$ suffice. This leaves both the total counts and the counts inside
individual atoms free. Neither the tie sizes nor a conversion of kilograms to
Entities were measured in this test.

For the Planck tick hypothesis take a lower bound $\tau\ge5\times10^{-44}$
seconds. As in the [ruler test](../strength/ruler_limit.md), this uses the
conventional value of a tick to test a Rule. There is no minimum spatial gap.
Even charging all 18 external contributions to Venus and Mars at this upper
bound gives an adverse relative acceleration of at most
$18L/(2^{401}\tau^2)<2.1\times10^{-20}$ meters per second squared. The example
count condition was chosen to make even that very short tick harmless. No
experiment here measures a count of 400.

Write $z$ for the projected position of Mars minus that of Venus. Internal
contributions cancel in each average. Unscreened terms of the checked signs
decrease the second difference. Thus $\Delta^2z\le b$ per tick, where
$b=18L/2^{401}$. Summing the change of first difference over $n$ steps and then
comparing the two $n$-step intervals gives

$$
z_{2n}-2z_n+z_0\le n^2 b.
$$

For $n\tau=9.5$ days the right side is under $1.5\times10^{-8}$ meters. Any
common acceleration cancels from this comparison. An additional **differential**
acceleration would matter. [Bend.lean](../../checks/Bend.lean) checks the finite
sum and the step inequality, and the measurement inequalities below, given their
hypotheses.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/Bend.lean
```

## Reading the planets

We took the calibrated directions from the alternate celestial coordinates in
the [HI-1A files](../verification.md#venus-and-mars). We identified the two
planets with the help of the ephemeris and followed the bright images. An
ordinary intensity maximum can land off center. In particular there are missing
columns through the bright planets. For the main estimate take a 19 by 19 pixel
square, omit missing pixels, subtract a floor, clip the weights and find their
weighted center. The program gives the windows and checks the camera orientation
against Hipparcos stars, including their proper motions.

| Date and approximate UTC | Venus column, row | Mars column, row | Distance to Venus, million km | Distance to Mars, million km |
| ------------------------ | ----------------: | ---------------: | ----------------------------: | ---------------------------: |
| Aug 17 at 00:24          |   1013.23, 585.24 |   643.72, 542.01 |                        250.29 |                       381.55 |
| Aug 26 at 12:24          |    896.42, 572.60 |   821.61, 540.32 |                        249.41 |                       382.69 |
| Sep 5 at 00:24           |    782.12, 555.81 |   998.42, 538.06 |                        248.03 |                       382.89 |

The fitted distances are to the estimated emission positions. We used the
spacecraft location in the file and iterated the light travel time with DE440s.
This gives us a way to test the directions **conditional on the ranges**. The
spacecraft position cancels when we subtract the two vectors from it.

For the three frames the star samples have 93, 98 and 84 matches respectively.
Median errors range from 0.096 to 0.108 pixels. The largest individual miss is
2.66 pixels rounded up. Within 180 pixels of either planet the largest miss in
the 32 matches is under 0.39 pixel. The star map was already used for pointing
in processing the images. This checks our reading of that map. Bright saturated
planets need a separate allowance.

## How much could the reading change?

For a planet with estimated range $r$ and unit direction $n$ take $u=e\cdot n$.
We use $ru$ in the subtraction. If the range error is at most $d$ and the
angular error at most $a$ radians, the error in this contribution is at most

$$
(r+d)a+d|u|.
$$

The chord between the two unit directions is at most the angle in radians.
Multiply by the largest range and add the effect of the change in the range at
fixed estimated direction.

Try the following bounds at each exposure.

- Use $a=0.03^\circ$ converted to radians, about one and a half pixels, for each
  direction. This includes identifying the center during the exposure, the sky
  calibration and corrections to the incoming direction.
- Use $d=100{,}000$ km per range. This is a trial tolerance on the inferred
  distance from the camera. The much smaller radio residuals for a fit from
  Earth would be the wrong errors to assign here.
- Allow 110,000 km in total for movement between emission and reception. This
  covers 50 km/s for each planet with the combined flight times below 2,200
  seconds. We assume ordinary propagation of light here.
- Allow another 35,000 km in total for the correspondence of the planet centers
  to the two material means and for the correspondence between exposure times
  and three equally spaced readings in the model. This assumes stable clocks and
  bounded changes during any timing offsets. The three exposure midpoints
  themselves agree with equal spacing to within a hundredth of a second.

These give absolute limits of about 498,000, 530,000 and 560,000 km on $z$. For
the second difference add them with weights $1,2,1$. No independence or Gaussian
assumption enters. We also varied the window size, intensity floor and clipping
level and tried interpolating across the missing columns. For each planet at
each date take the largest change in the projection over the 72 choices. Charge
that change at the upper range on top of all the previous allowances.

| First, middle and last dates  | Second difference, km | Lower bound with trial errors | Also vary the image measurements |
| ----------------------------- | --------------------: | ----------------------------: | -------------------------------: |
| Aug 17, Aug 26, Sep 4         |             2,135,382 |                        24,779 |                         −223,981 |
| Aug 18, Aug 27, Sep 5         |             2,272,526 |                       148,806 |                          −57,465 |
| Aug 17, Aug 26 at noon, Sep 5 |             2,453,092 |                       336,142 |                          130,193 |

The first two intervals are nine days on a side. Only the nine-and-a-half-day
case keeps the sign under the combined allowances. The rows share a range model
and some images. These are sensitivity checks on one event. The bounds on
systematic errors have no assigned confidence level.

In the last row, even a differential effect that always helped would need to
reach at least $1.9\times10^{-4}$ meters per second squared somewhere under the
combined allowances. To see this, divide 130,000 km by the squared interval in
seconds. A competing Rule could also change the reduction from images to
positions.

**Did we put the answer into the ranges?** Keep the distances and turn just the
middle direction to Mars a quarter degree toward $e$. That adds 1.60 million km
to the middle projection, fits easily inside the Mars ball and flips the second
difference to about $-750{,}000$ km. The actual image constrains that turn. This
check of the geometry alone doesn't construct a trajectory under the Rule.

### Reproduce the image comparison

Use Python 3.13 with NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3 and jplephem 2.24.
Put the [listed files](../verification.md#venus-and-mars) in `data/`. The
filenames and the seven exposure times are in the program. The Hipparcos table
is saved as `hipast`. Astropy warns about the unused `CROTA` card and ignores an
integer blanking card in the floating point image. Keep the NaNs.

```python
from hashlib import sha256
from io import StringIO
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from jplephem.spk import SPK
from scipy.spatial import cKDTree

data = Path("data")
au = 149597870.7
axis = np.array([1.0, -24.0, -12.0])
axis /= np.linalg.norm(axis)
angles = np.radians(0.03)
distance_error = 1e5  # km for each range
delay_error = 110000.0  # km, both planets
center_error = 35000.0  # km, both planets, including timing
# Zero-based image windows followed by distances in 10000 km.
frames = {
    "0817": ((1013, 585), (644, 542), 25029, 38155),
    "0826": ((903, 573), (813, 540), 24946, 38266),
    "0904": ((794, 558), (980, 539), 24820, 38291),
    "0818": ((1001, 584), (662, 542), 25022, 38171),
    "0827": ((890, 572), (831, 540), 24935, 38273),
    "0905": ((782, 556), (998, 538), 24803, 38289),
    "0826_120901": ((896, 573), (822, 540), 24941, 38269),
}


def filename(tag):
    stamp = tag if "_" in tag else tag + "_000901"
    return data / ("2008" + stamp + "_24h1A_br11.fts")


# Hipparcos query. The server adds a timestamp above the column names.
rows = Path("data/hipast").read_text().splitlines()
headers = next(i for i, row in enumerate(rows) if row.startswith("HIP\tVmag\t"))
stars = np.genfromtxt(StringIO("\n".join(rows[headers + 3 :])), delimiter="\t")
hip, mag, ra, dec, ma, md = stars[np.isfinite(stars).all(axis=1)].T


def stars_in_frame(a, w, t, centers):
    yrs = 2000 + (t - 2451545) / 365.25 - 1991.25
    icrs = np.column_stack(
        [ra + yrs * ma / (3.6e6 * np.cos(np.radians(dec))), dec + yrs * md / 3.6e6]
    )
    xy = w.all_world2pix(icrs[np.cos(np.radians(ra - w.wcs.crval[0])) > 0.7], 0)
    pts = xy[
        np.isfinite(xy).all(axis=1) & (xy > 6).all(axis=1) & (xy < 1017).all(axis=1)
    ]
    near = cKDTree(pts).query(pts, k=2)[0][:, 1]
    out = []
    for (x, y), other in zip(pts, near, strict=True):
        j, k = round(x), round(y)
        patch = a[k - 5 : k + 6, j - 5 : j + 6]
        if other < 16 or not np.isfinite(patch).all() or patch.max() < 1:
            continue
        signal = np.maximum(patch - np.median(patch) - 0.3, 0)
        index = np.arange(-5, 6)
        dx = index @ signal.sum(axis=0) / signal.sum() + j - x
        dy = index @ signal.sum(axis=1) / signal.sum() + k - y
        nearby = np.min(np.linalg.norm(centers - [x, y], axis=1)) < 180
        out.append([np.hypot(dx, dy), nearby])
    errs, local = np.array(out).T
    print(
        "stars, median, worst, local count, local worst",
        len(errs),
        round(np.median(errs), 4),
        round(errs.max(), 4),
        int(local.sum()),
        round(errs[local > 0].max(), 4),
    )


def center(a, seed, k=9, base=3, limit=80, fill=False):
    x, y = seed
    ix, iy = x + np.arange(-k, k + 1), y + np.arange(-k, k + 1)
    cut = a[np.ix_(iy, ix)]
    flux = np.nan_to_num(np.clip(cut - base, 0, limit), nan=0)
    # An alternative treatment of masked columns.
    if fill:
        columns = np.isfinite(cut).any(axis=0)
        for row in flux:
            row[~columns] = np.interp(ix[~columns], ix[columns], row[columns])
    return np.array([ix @ flux.sum(0), iy @ flux.sum(1)]) / flux.sum()


def direction(w, centers):
    lon, lat = np.radians(w.all_pix2world(centers, 0)).T
    return np.column_stack(
        [np.cos(lon) * np.cos(lat), np.sin(lon) * np.cos(lat), np.sin(lat)]
    )


def exposure(tag):
    p = filename(tag)
    h = fits.getheader(p)
    a = fits.getdata(p)
    t = Time(h["DATE-AVG"], scale="utc").tdb.jd
    w = WCS(h, key="A", fix=False)
    c1, c2, r1, r2 = frames[tag]
    radii = np.array([r1, r2]) * 1e4
    print(tag, sha256(p.read_bytes()).hexdigest(), h["DATE-AVG"])
    centers = np.array([center(a, c) for c in (c1, c2)])
    stars_in_frame(a, w, t, centers)
    u = direction(w, centers) @ axis
    z = (radii * u) @ [-1, 1]
    err = (
        angles * (radii.sum() + 2 * distance_error)
        + distance_error * abs(u).sum()
        + delay_error
        + center_error
    )
    print(
        "x,y, projections, z and bound",
        centers.ravel().round(2),
        u.round(6),
        round(z),
        round(err),
    )
    # Let every center use any of these choices separately.
    deviations = []
    for j, c in enumerate((c1, c2)):
        trial = [
            center(a, c, k, b, m, f)
            for k in (7, 8, 9, 10)
            for b in (1, 3, 10)
            for m in (25, 80, 400)
            for f in (False, True)
        ]
        us = direction(w, np.array(trial)) @ axis
        deviations.append((radii[j] + distance_error) * np.max(abs(us - u[j])))
    return z, err, sum(deviations), t, h, centers


def test(images, tags):
    x, y, d, t, _, _ = zip(*(images[key] for key in tags), strict=True)
    assert abs(t[0] - 2 * t[1] + t[2]) < 0.01 / 86400
    bend = np.dot([1, -2, 1], x)
    worst = bend - np.dot([1, 2, 1], y)
    print(
        tags,
        round(bend),
        "after allowances",
        round(worst),
        "km",
        "acceleration",
        worst * 1000 / ((t[1] - t[0]) * 86400) ** 2,
    )
    change = np.dot([1, 2, 1], d)
    print(
        "choices of centers, remaining lower bound",
        round(change),
        round(worst - change),
    )
    assert worst > 0
    if tags[1] == "0826_120901":
        assert worst - change > 120000


images = {tag: exposure(tag) for tag in frames}
for tags in [
    ("0817", "0826", "0904"),
    ("0818", "0827", "0905"),
    ("0817", "0826_120901", "0905"),
]:
    test(images, tags)

kernel = data / "de440s.bsp"
assert (
    sha256(kernel.read_bytes()).hexdigest()
    == "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"
)
de = SPK.open(str(kernel))
names = "Sun Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune Pluto".split()
ids = [10, 1, 2, 3, 4, 5, 6, 7, 8, 9]
# Reference ranges. Positions from the kernel are in kilometers.
tilt = np.radians(23.439291111)
c, s = np.cos(tilt), np.sin(tilt)
rotation = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
for tag, (_, _, _, t, h, centers) in images.items():
    spacecraft = (
        de[0, 10].compute(t)
        + rotation @ np.array([h["HAE" + letter + "_OBS"] for letter in "XYZ"]) / 1000
    )
    for j, body in enumerate((2, 4)):
        delay = 0
        for _ in range(4):
            vec = de[0, body].compute(t - delay) - spacecraft
            distance = np.linalg.norm(vec)
            delay = distance / 299792.458 / 86400
        assert round(distance, -4) == frames[tag][2 + j] * 10000

# The boxes around the reference orbit positions are part of the hypothesis.
t0 = images["0817"][3]
times = t0 + np.arange(19 * 8 + 1) / 8
p = np.array([de[0, i].compute(times) for i in ids]) / au
r = np.array([0.02, 0.003, 0.004, 0.02, 0.05, 0.2, 0.2, 0.2, 0.2, 0.03])
width = r[:, None, None] + r[None, :, None]
dist = np.linalg.norm(p[:, None] - p[None, :], axis=2)
upper, lower = dist + width, dist - width
z = np.einsum("ist,s->it", p, axis)
assert upper.max() < 100
for i, sign in [(2, 1), (4, -1)]:
    for k in range(len(p)):
        if k == i:
            continue
        # Favorable force direction for Venus or Mars.
        gap = np.min(sign * (z[k] - z[i])) - r[k] - r[i]
        if gap > 0:
            print(names[i], names[k], "along axis", gap)
            continue
        # An entire third group must count. Every closer distance
        # group inside k must also count.
        margins = np.min(lower[i, k] - np.maximum(upper[i], upper[k]), axis=1)
        j = margins.argmax()
        assert margins[j] > 0 and lower[i, k].min() > 2 * r[k]
        print(names[i], names[k], "via", names[j], margins[j])
tau = 5e-44
amp = 18 * (100 * au * 1000) / (2**401 * tau**2)
print("m/s^2 and meters over 9.5 days", amp, amp * (9.5 * 86400) ** 2)

# Can the reference geometry and ranges alone decide the sign?
k = "0826_120901"
mid, _, _, _, h, centers = images[k]
u = direction(WCS(h, key="A", fix=False), centers)[1] @ axis
da = np.radians(0.25)
delta = (u * (np.cos(da) - 1) + np.sqrt(1 - u * u) * np.sin(da)) * frames[k][3] * 10000
print(
    "increase at middle date",
    delta,
    "new bend",
    images["0817"][0] - 2 * (mid + delta) + images["0905"][0],
)
```

## How fast does an orbit shrink?

In the
[equal-share proposal](../../rules/equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first)
we can repeat each previous step before applying the inward correction. Let $x$
be the relative position and $N$ the sum of the counts in the two groups.

We can test the order of these two operations in a regime where the rounding of
the fraction is small. Use an isolated pair of compact groups with fixed counts.
Write $r=|x|$ in ruler gaps and $v$ for the previous relative step. For $r\gg1$
the change of the step is approximately

$$
-\frac{N}{r^3}x-\frac{N}{r^3}v.
$$

The first term supplies the leading ellipse. The second term opposes the motion.
For this calculation we assume a well-resolved orbit and rounding errors smaller
than the second term. One sufficient scaling is $1/r\ll |v|/r\ll1$ throughout
the orbit. We assume no upper speed of one ruler gap per tick.

Use the same
[leading ellipse and integration over a turn](recorded_positions.md#where-the-formula-comes-from)
as for the previous-position proposal. There $a$ is the semimajor axis, $e$ the
eccentricity, $p=a(1-e^2)$, $L^2=Np$ and $P_0$ is the period in ticks. Over a
single turn we can use the leading, constant $L$ inside the first-order loss
integral. The energy change per tick is $-N|v|^2/r^3$. Use

$$
|v|^2=\frac{N^2}{L^2}(1+2e\cos\phi+e^2),\quad
\frac{1}{r}=\frac{1+e\cos\phi}{p},\quad dt=\frac{r^2}{L}d\phi.
$$

The mean of $(1+2e\cos\phi+e^2)(1+e\cos\phi)$ over a turn is $1+2e^2$. Thus

$$
\Delta E\simeq-\frac{2\pi N^3(1+2e^2)}{L^3p},\qquad
\frac{\Delta P_0}{P_0}\simeq
-\frac{12\pi^2}{P_0}\frac{1+2e^2}{(1-e^2)^{5/2}}.
$$

As before, take a ratio to eliminate the unknown tick duration. The inputs are
the measured periods and eccentricities in the
[binary comparison](recorded_positions.md#a-test-without-a-time-calibration) and
[Will's Table 8](https://arxiv.org/pdf/1403.7377#page=73) for PSR J1738+0333.
Use absolute values of the period derivatives.

| Pair of systems                       | Predicted ratio | Timing ratio after reported corrections |
| ------------------------------------- | --------------: | --------------------------------------: |
| Double Pulsar divided by Hulse–Taylor |           0.560 |                                   0.521 |
| J1738+0333 divided by Double Pulsar   |           0.278 |                                   0.021 |

The change of order lets a nearly circular orbit shrink. It gives a poor account
of how fast different orbits shrink under these assumptions. The second
discrepancy is about a factor of thirteen. The two binaries in that row are both
close to circular. The difference between their periods alone is insufficient to
account for their different rates of change. A rule that only adjusts the common
strength cannot resolve this.
