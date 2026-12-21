# Where should the cylinders go for half the signal?

> **[Traditional physics and experiments](../README.md)** · The proposed null
> setting depends on how the cylinders contribute to the measured phase.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

_Research notes, December 20, 2026_

In the [2014 atom experiment](https://arxiv.org/pdf/1412.7954#page=5) the
researchers moved two platforms of tungsten cylinders between two settings. Call
the settings far and close. Suppose we put each platform exactly halfway between
its two positions. Would the reading also be halfway between the two readings?

**Our estimate is 47.65% of the way from far to close** for equal loads. To get
halfway, move the upper platform about **4.85 mm farther down** and the lower
one a little farther up.

This is a proposed test. The team reported the change between the two endpoints.
We have no measurement at the new setting.

## A third reading

Use the top of the lower cloud's flight as height zero. The numbers give the
heights of the cylinder centers in millimeters.

| Setting                    | Lower set | Upper set |
| -------------------------- | --------: | --------: |
| Far, $F$                   |     $-74$ |     $377$ |
| Half the travel            |     $-17$ |     $319$ |
| Predicted half signal, $M$ |  $-16.98$ |  $314.15$ |
| Close, $C$                 |      $40$ |     $261$ |

Use the same signed difference in phase between the two clouds each time. Call
it $Y$. After correcting for the other moving parts, the prediction at the
unrounded setting is

$$
\boxed{2Y_M-Y_F-Y_C=0}.
$$

The first and last readings tell us what the middle one should be. The cylinder
geometry and the path of the atoms tell us **where to put the platforms before
looking at any of the three readings**.

### Why two different loads are fine

Choose the height of the lower platform so its contribution is halfway between
its two endpoint contributions. Do the same calculation separately for the upper
platform. In each case we follow exactly the same material as it moves. Here are
the results of the calculation below.

| Setting         | Lower set's fraction of its change | Upper set's fraction of its change |
| --------------- | ---------------------------------: | ---------------------------------: |
| Half the travel |                            0.49984 |                            0.45303 |
| Half the signal |                            0.50000 |                            0.50000 |

Suppose one set contains twice as many material Entities as the other. Double
all three contributions from that set. Its middle contribution is still the
average of the other two. Add the sets together and the average still works. The
same argument covers any two fixed counts, a common instrument gain and an
unchanged background. The
[algebra is checked in Lean](../../checks/FiveReadings.lean).

For the numerical heights we approximate each set by a uniform distribution over
its twelve cylinders. Counts can vary among atoms. How the Entities are
distributed **within** each set matters. With equal total counts the lower set
supplies about 50.23% of the full change. This weighting gives the 47.65%
estimate for half the travel.

## What could spoil the test?

The [authors' breakdown](https://arxiv.org/pdf/1412.7954#page=5) assigns 97.0%
of the measured change to the cylinders, 2.8% to their supports and 0.2% to
other moving components. That last 3% is larger than the difference between
47.65% and 50%. We need the change due to the supports at **all three**
settings. Multiplying every reading by 0.97 would leave the test unchanged.

An experiment could repeat the motion with empty supports, check how the missing
load changes the supports' positions and subtract their contribution. An
unchanged Earth and apparatus cancel for repeated paths. A shift of the clouds,
a tilt, or a changing field can leave a signal. With equally spaced runs,
averaging each setting in the sequence $F,M,C,C,M,F$ also cancels a background
drifting linearly in time.

For a real test we would calculate the heights from independently measured
flights, the cylinder survey and the instrument response. Whether the hardware
can reach the two intermediate heights simultaneously needs checking. The
decimal places in our table let us check the calculation.

### How sensitive is the prediction?

Our paths drop 125 mm from the apex in one pulse interval. Repeat the
calculation for two other drops, keeping the original $M$ fixed. The last column
assumes equal counts.

| Drop in mm | Lower fraction at $M$ | Upper fraction at $M$ | Combined fraction |
| ---------: | --------------------: | --------------------: | ----------------: |
|        115 |               0.49581 |               0.50446 |           0.50013 |
|        125 |               0.50000 |               0.50000 |           0.50000 |
|        135 |               0.50384 |               0.49588 |           0.49989 |

The two errors largely cancel for equal loads. Moving the sets closer together
by 0.1 mm **each** at $M$ changes the combined fraction by about 0.001.

As a check on what the test can distinguish, keep those heights and the nominal
path. Change only how the magnitude of one Entity's attraction falls with
distance $r$. With equal counts, $1/r$ gives a combined fraction of 0.50866,
$1/r^2$ gives 0.50000 and $1/r^3$ gives 0.49861. Measuring both sets separately
would preserve differences that cancel in the sum.

Any other theory giving the same additive inverse square and probe response
passes the same test. A successful result would leave the origin of the strength
open.

## Where the heights come from

Use the [original ruler Rule](../../rules/original_ruler.md#the-proposed-rule),
with the clock gap equal to the original unit $U$. A source Entity at vertical
displacement $z$ and lateral distance $\rho$ contributes

$$
U^3\frac{z}{(\rho^2+z^2)^{3/2}}
$$

to the vertical change of step per tick. Write $D(z)$ for the lower cloud's
response minus the upper cloud's, per source Entity, leaving out the common
factor. Here the argument $z$ gives the height of a **set of cylinder centers**
above the lower apex.

For each set average the geometric part over the cylinders and the two flights.
Use the
[geometry and triangular weighting](atom_experiments.md#reproducing-the-estimate)
from the earlier comparison. The
[clouds are 328 mm apart](https://arxiv.org/pdf/1412.7954#page=4). Each
[pulse interval is 160 ms](https://arxiv.org/pdf/1412.7954#page=8). As before,
we omit recoil, cloud spread, transverse motion and finite pulse duration.

For the lower platform solve

$$
2D(z)=D(-74)+D(40).
$$

For the upper one solve $2D(z)=D(377)+D(261)$. We bisect each interval, keeping
a pair of heights that bracket the target. The reported phase never enters these
equations.

### Can we test whether the same count measures inertia?

Start at $F$. Move only the lower set to its close position and record the
change $S_L$. Return to $F$ and do the same for the upper set to get $S_U$.
After correcting for the moving hardware, we predict

$$
\frac{S_L}{S_U} =
\frac{N_L}{N_U}\frac{D(40)-D(-74)}{D(261)-D(377)}
\simeq 1.00937\frac{N_L}{N_U}.
$$

Could we get the ratio of counts a different way? Let the same two loads push
off each other in an isolated experiment. Measure the magnitudes $v_L,v_U$ of
their opposite velocity changes. Suppose the push, like the pair contributions
in
[§7 of the gravity paper](../../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have),
leaves the arithmetic center of all the Entities moving as before. The
[Rule for the motion of a pair](../../rules/inertia.md) would give us this
property even for loads whose members move differently. Then $N_L v_L=N_U v_U$.
The two experiments together should give

$$
\boxed{\frac{S_L v_L}{S_U v_U}\simeq1.00937}.
$$

This adds a hypothesis about a nongravitational push. The experiment must
account for the recoil of anything else involved. It tests whether a load that
is twice as hard to move also produces twice the pull after allowing for
geometry. Multiplying every count by eight still leaves both ratios unchanged.

## What does the existing measurement tell us about one?

Now use the endpoint measurement. Write $N$ for the number of material Entities
in all 24 cylinders, split equally for this estimate. Let $m$ be the number of
ticks in **one** pulse interval.

The
[sum of the weights](../../rules/original_ruler.md#what-does-the-second-reader-see)
of the single-tick changes over the two intervals is $m^2$. We approximate the
weighted average along the paths by an integral. The calculated change in
response per source Entity, averaged over both sets, is

$$
K=\tfrac12 |D(40)-D(-74)+D(261)-D(377)|
\approx 3.7371\times10^{-5}\ \mathrm{mm}^{-2}.
$$

In the
[ideal optical readout](../strength/entity_counts_and_the_2014_experiment.md#reproducing-the-calculation)
we take $k\simeq4\pi/\lambda$ with
[$\lambda\simeq780.24$ nm](https://ohmori.ims.ac.jp/wp-content/uploads/2023/05/5.4-Rubidium-87-D-Line-Data.pdf#page=15).
The estimated cylinder part of the measured phase, $0.970\times0.547870$
radians, corresponds to about **33 nanometers** after division by $k$. That is a
difference of weighted displacements between clouds and settings.

Thus the experiment gives us a target for the product

$$
\boxed{N m^2 U^3 \simeq \frac{0.970\times0.547870}{k K}
\simeq 0.88\ \mathrm{mm}^3}.
$$

The cubic millimeters come from dividing a length by an inverse area. There is
no assumption that an Entity occupies a cube. We have used the geometry, optical
scale, estimated path and measured effect. We have used no value of $G$, no
duration per tick and no conversion between kilograms and Entities. **This is an
inference from gravity.** To predict the phase without calibration we would have
to get the left side independently.

### An upper bound

If we have independent lower bounds $N_0$ and $m_0$ on the two counts, the
nominal result puts $U$ at most around

$$
\frac{0.96\ \mathrm{mm}}{N_0^{1/3}m_0^{2/3}}.
$$

For example, let $V$ be the total cylinder volume. Define $a=(V/N)^{1/3}$. This
is a length derived from the average number per volume. The measurement gives
$m^2(U/a)^3\simeq3.13\times10^{-8}$.

If we additionally use the proposed
[Planck tick](../../rules/gravity_and_the_present.md#what-happens-at-a-tick),
then $m\simeq2.97\times10^{42}$ and $U/a\simeq1.53\times10^{-31}$. For an
illustrative average of at least one material Entity per cubic nanometer, this
would give $U\lesssim1.53\times10^{-40}$ m. The density assumption is separate.
The
[tabulated Planck time](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45)
itself uses $G$, so this last conversion cannot serve as an independent
explanation of gravitational strength.

Could we count the Entities with more readings? A
[comparison of two and sixteen Entities](../../rules/five_readings.md) shows
exactly what central measurements can miss and what we gain by moving sideways.

## Checking the numbers

<details>
<summary>Run the calculation with Python 3 and NumPy</summary>

All lengths in the code are in millimeters. The source height integral is
analytic. For a proposed magnitude $1/r^p$, the integrand for vertical
displacement $z$ is $z/r^{p+1}$. The code uses the difference of the negative
antiderivative at the bottom and top. Gauss–Legendre quadrature handles disk
radius, angle and each half of the pulse sequence.

```python
from math import pi, sqrt

import numpy as np
from numpy.polynomial.legendre import leggauss

R, H = 49.95, 150.11
far, close = np.array([-74., 377.]), np.array([40., 261.])


def response(drop=125., order=18, power=2):
    x, w = leggauss(order)
    s = (1+x)/2
    rings = np.array([2., 2*sqrt(3)])[:, None, None]
    lateral2 = (R**2 * (rings**2 + s[:, None]**2
                + 2*rings*s[:, None]*np.cos(pi*s))).ravel()
    disk = (w*s)[:, None]*w[None, :]/4
    area = np.tile(disk.ravel(), 2)
    u = np.r_[x-1, x+1]/2
    weights = np.tile(w, 2)*(1-abs(u))/2
    path = drop*(u-6/160)**2
    assert abs(area.sum()-1) < 1e-12 and abs(weights.sum()-1) < 1e-12

    def primitive(r2):
        if power == 1:
            return -np.log(r2)/2
        return r2**((1-power)/2)/(power-1)

    def one(z):
        h = z + path[:, None]
        bottom = primitive(lateral2+(h-H/2)**2)
        top = primitive(lateral2+(h+H/2)**2)
        return ((bottom-top)*area).sum(axis=1) @ weights / H

    def D(heights):
        return np.array([one(z)-one(z-328) for z in heights])

    return D


def midway(D):
    a, b = far.copy(), close.copy()
    base, end = D(a), D(b)
    assert (end > base).all()
    target = (base+end)/2
    for _ in range(36):
        z = (a+b)/2
        below = D(z) < target
        a, b = np.where(below, z, a), np.where(below, b, z)
    assert np.max(abs((D(z)-base)/(end-base)-.5)) < 1e-9
    return z


def fractions(D, z):
    span = D(close) - D(far)
    moves = D(z) - D(far)
    return moves / span, moves.sum() / span.sum()


D = response()
middle = midway(D)
assert np.max(abs(middle-midway(response(order=24)))) < 1e-6
print("Half signal", middle)
print("Half travel", fractions(D, (far+close)/2))
for drop in (115, 125, 135):
    print("Drop", drop, fractions(response(drop), middle))
for p in (1, 2, 3):
    print("Power", p, fractions(response(power=p), middle))
print("Height errors", fractions(D, middle + [.1, -.1]))

span = D(close) - D(far)
print("Lower fraction", span[0]/span.sum())
print("Geometry factor for the recoil test", span[0]/span[1])
K = abs(span.mean())
k = 4*pi/0.00078024
product = 0.970*0.547870/(k*K)
V = 24*pi*R**2*H
print("K, product, product per volume", K, product, product/V)

# Optional conversion using a Planck tick.
m = 0.160/5.391247e-44
print("m, U/a", m, (product/V/m**2)**(1/3))
```

</details>
