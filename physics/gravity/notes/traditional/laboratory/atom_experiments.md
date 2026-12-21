# What if we use the same cylinders twice?

> **[Traditional physics and experiments](../README.md)** · The cylinder
> calculation uses the apparatus geometry, a source law and a model of the atom
> interferometers.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

_Research notes, December 20, 2026_

In 2014 the experimenters moved two platforms of tungsten cylinders and watched
two clouds of atoms. In 2015 they kept the platforms still and watched three
clouds. Both experiments measured a change of phase. Can we say how large the
second effect ought to be **compared with the first**?

The reported changes were
[0.547870(63) radians in 2014](https://arxiv.org/pdf/1412.7954#page=5) and
[0.5533(6) radians in 2015](https://arxiv.org/pdf/1501.01500#page=4). Their
ratio, 2015 divided by 2014, is about **1.010**.

Using the drawing of the 2015 apparatus for the missing positions gives a rough
cylinder-only ratio of **0.98**. A centimeter of uncertainty in a platform
height is enough to change the result by more than the difference. The two
measured phases include other effects. We can explain why the signals could be
of comparable size. We cannot claim a precision prediction of either
measurement.

## Why the strength drops out

Suppose the closest part of any cylinder is many ruler gaps away from every
atom. The [two projections](../../rules/gravity_and_the_present.md) and the
[Rule using equal shares](../../rules/equal_shares.md) both give the same
leading contribution to a vertical step from an Entity at height $z$ above the
atom and lateral distance $\rho$. Apart from a common factor it is

$$
\frac{z}{(\rho^2+z^2)^{3/2}}.
$$

One power in the denominator comes from taking the vertical component. Two come
from the distance dependence of the pull. The falling atom is a Collection. Its
count cancels when we average the contributions to its constituents in a nearly
uniform field across that atom.

Assume the two experiments used the same distribution of material Entities in
the cylinders, apart from their placement. We approximate each cylinder by the
same uniform distribution. The total number may be unknown. Individual tungsten
atoms need not contain equal numbers.

The phase of an ideal three-pulse measurement is proportional to the weighted
average acceleration. We use the
[same response assumption as in the earlier calculation](../strength/entity_counts_and_the_2014_experiment.md#reproducing-the-calculation).
The two experiments used the same nominal pulse interval and we assume the same
effective wave vector. Their common readout factor and the factor $Nh^3/\tau^2$
cancel when we form a ratio. Here $N$ counts the source Entities, $h$ is the
ruler gap and $\tau$ the duration of a tick. No value for any of them enters the
calculation.

This comparison is limited to the distant regime. It is also a prediction of
ordinary inverse-square attraction with the same assumptions about
superposition. It cannot identify the projections.

## What the two measurements subtract

Let $F(z)$ be the response of a single cloud to one platform whose cylinder
centers are $z$ above the top of the cloud's flight. Use millimeters throughout.
All lengths can equally well be divided by the cylinder radius. The overall
length factor cancels.

**2014.** Put $D(z)=F(z)-F(z-328)$ for the two clouds. The
[clouds were 328 mm apart](https://arxiv.org/pdf/1412.7954#page=4). The
[two sets of center heights](https://arxiv.org/pdf/1412.7954#page=5) were
measured relative to the lower cloud's apex. Moving the platforms gives a signal
proportional to

$$
S_{14}=|D(40)+D(261)-D(-74)-D(377)|.
$$

An unchanged contribution from the Earth or the apparatus cancels when we take
the difference between the two settings.

**2015.** Call the [cloud spacing](https://arxiv.org/pdf/1501.01500#page=3)
$d=309.8$ mm. Let $z_1,z_2$ be the platform heights above the **middle** apex.
For this experiment put

$$
C(z)=F(z-d)-2F(z)+F(z+d),\qquad
S_{15}=|C(z_1)+C(z_2)|.
$$

We use the pulse timing of each run in its own $F$. The three-cloud difference
cancels a constant field and a field changing linearly with height for equally
spaced, equally sampled trajectories. Any curvature from the rest of the
apparatus or Earth remains.

## How well do we know the heights?

The [2015 report, Figure 1a](https://arxiv.org/pdf/1501.01500#page=2) shows a
schematic. I could not find numerical platform heights in the report. As a rough
reading, use the distance between the red centers of the upper and lower clouds
for a scale of $2d$. The lower and upper cylinder centers appear about $0.08$
and $0.41$ of this distance above the middle cloud. That suggests roughly 50 and
250 mm. There is perspective in the drawing. We cannot treat its scale as exact.
This estimate uses no horizontal readings from the acceleration curve in panel
b.

For a reproducible reading, in a 1774 by 1499 rendering of the authors' Figure 1
the cloud centers lie near image rows 1045, 685 and 305 from the top. The two
cylinder rows lie near 625 and 385. That gives heights of 50.2 and 251.2 mm
before rounding. The decimals describe the arithmetic only.

| Lower height in mm | Upper height in mm | $S_{15}/S_{14}$ |
| -----------------: | -----------------: | --------------: |
|               50.2 |              251.2 |           0.984 |
|                 50 |                250 |           0.988 |
|                 40 |                250 |           0.928 |
|                 60 |                250 |           1.037 |
|                 50 |                240 |           1.036 |
|                 50 |                260 |           0.937 |

The team placed the masses to maximize the response. In the idealized model we
can allow the platforms to slide anywhere subject only to a separation of at
least one cylinder height. A numerical search gives a maximum ratio of about
**1.20**, near 67 and 217 mm. Real platforms have thickness and mechanical
constraints. Maximization alone cannot tell us the heights that were used.

There is a second limitation. The 2014 team attributed 97% of their phase change
to the cylinders, with the balance from other moving parts. For 2015 we would
need the corresponding contributions to the second difference. Dividing the full
2015 signal by just 97% of the 2014 signal would mix two different definitions.
We report the measured totals and the separate idealized cylinder calculation.

## Reproducing the estimate

The [2014 dimensions](https://arxiv.org/pdf/1412.7954#page=5) give cylinder
radius $R=49.95$ mm and height $H=150.11$ mm. Average over two rings of six
cylinders with centers at radii $2R$ and $2\sqrt3R$. At a lateral distance
$\rho$ the exact average over the cylinder's vertical extent in the distant
approximation is

$$
\frac{1}{H}\left(\frac{1}{\sqrt{\rho^2+(z-H/2)^2}}
-\frac{1}{\sqrt{\rho^2+(z+H/2)^2}}\right).
$$

The [2014 central pulse](https://arxiv.org/pdf/1412.7954#page=4) preceded the
apex by about 6 ms. The
[2015 central pulse](https://arxiv.org/pdf/1501.01500#page=2) followed it by 5
ms. Both pulse intervals were 160 ms
([2014 methods](https://arxiv.org/pdf/1412.7954#page=8)). Use the dimensionless
pulse time $u$ from $-1$ to $1$ and let $b$ be the time of the apex in those
units. The triangle weight $1-|u|$ comes from taking the second difference of
the three positions of a body whose acceleration varies during flight.

We assume a parabolic trajectory with drop $B(u-b)^2$ from the apex. The
vertical extent of the red regions in Figure 1b is roughly 120 mm. We use a
nominal $B=125$ mm and repeat with 115 and 135 mm. At the schematic heights the
three ratios are 0.984, 0.978 and 0.989 respectively. The flight path is an
input. We are not predicting the Earth's field. Recoil, cloud size, transverse
motion, density variations and finite pulse lengths are among the effects
omitted.

This Python 3 calculation uses NumPy and Gauss–Legendre quadrature. It evaluates
the ratio before using either measured phase.

```python
from math import ceil, sqrt

import numpy as np
from numpy.polynomial.legendre import leggauss

R, H, d = 49.95, 150.11, 309.8


def cylinder_responses(order, drop):
    x, w = leggauss(order)
    radius = R * (1 + x) / 2
    angle = np.pi * (1 + x) / 2
    rings = R * np.array([2, 2 * sqrt(3)])[:, None, None]
    lateral2 = (
        rings**2 + radius[:, None] ** 2
        + 2 * rings * radius[:, None] * np.cos(angle)
    ).ravel()
    disk = (w * radius / R)[:, None] * w[None, :] / 2
    area = np.tile(disk.ravel() / 2, 2)
    u = np.r_[x - 1, x + 1] / 2
    weights = np.tile(w, 2) * (1 - abs(u)) / 2

    def plane(z, apex):
        path = drop * (u - apex)**2
        results = []
        for part in np.array_split(z, 1 + len(z) // 64):
            height = part[:, None, None] + path[None, :, None]
            bottom = 1 / np.sqrt(lateral2 + (height - H / 2)**2)
            top = 1 / np.sqrt(lateral2 + (height + H / 2)**2)
            average = ((bottom - top) * area).sum(axis=2) / H
            results.extend((average * weights).sum(axis=1))
        return np.array(results)

    z = np.array([40, 261, -74, 377])
    change = plane(z, 6/160) - plane(z - 328, 6/160)
    first = abs(change @ np.array([1, 1, -1, -1]))

    def relative(z):
        apex = -5/160
        return (
            plane(z-d, apex) - 2 * plane(z, apex) + plane(z+d, apex)
        ) / first

    return first, relative


def responses(order, drop):
    return cylinder_responses(order, drop)[1]


sketch = np.array([685-625, 685-385]) * 2*d / (1045-305)
for drop in [115, 125, 135]:
    ratio = responses(18, drop)
    print(drop, abs(ratio(sketch).sum()))

ratio = responses(18, 125)
for pair in [(50, 250), (40, 250), (60, 250), (50, 240), (50, 260)]:
    print(pair, abs(ratio(np.array(pair)).sum()))

for order, steps in [(10, 150), (14, 300), (18, 300)]:
    # One grid step is H/steps. Keep the best earlier height
    # at least H below each potential second height.
    n = ceil(1000 * steps / H)
    z = np.arange(-n, n + 1) * H / steps
    response = responses(order, 125)(z)
    best = max(
        (np.maximum.accumulate(v[:-steps]) + v[steps:]).max()
        for v in (response, -response)
    )
    print(order, steps, best)

print("Measured total phase ratio", 0.5533 / 0.547870)
```

The search spans a meter above and below the middle apex. Outside that interval
the nearest part of a cylinder is over 480 mm from every sampled cloud height at
the nominal drop. The absolute second difference of a single platform there is
at most $4/480^2$ in the same inverse-square units. Even adding the best single
platform in the search to that bound falls short of the best pair. Doubling the
grid density and increasing the integration order leaves the quoted two-decimal
maximum unchanged.

[Can we recover the platform positions from the curves?](reading_the_cylinders.md)
