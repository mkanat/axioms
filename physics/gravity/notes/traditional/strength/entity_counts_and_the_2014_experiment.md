# How many Entities are in a falling atom?

> **[Traditional physics and experiments](../README.md)** · This calculation
> fixes the scale with measured gravity and a mass conversion. The atom counts
> are hypotheses.

[Gravity](../../../README.md) ·
[Source strength and inertia](../../topics/strength.md)

_Research notes, December 20, 2026_

Suppose one rubidium atom contains one more Entity than another. Release them
side by side near a cylinder of tungsten. Does one fall faster?

Under the
[Rule we got from two projections](../../rules/gravity_and_the_present.md#how-would-that-make-anything-fall),
the extra Entity gives the atom one more share of the attraction and one more
share of the inertia. We can see the cancellation with just two atoms. Then we
can try the same Rule on an experiment with 24 cylinders.

## Which atom's count matters?

Measure distances in gaps on the time ruler. At each tick, the change in the
step of material Entity $i$ is

$$
\Delta^2 x_i = \sum_{j\ne i}
\frac{x_j-x_i}{r_{ij}(1+r_{ij}^2)}.
$$

Here $r_{ij}$ is the separation of the two Entities. **The equation has no
adjustable multiplier.**

Take atom $A$ with $N_A$ Entities and atom $B$ with $N_B$. Each atom is a
Collection. Suppose their sizes are small enough compared with their separation
$r$ that all the contributions from $B$ to $A$ have practically the same
direction and length.

There are $N_A N_B$ pairs across the two atoms. The internal pulls in $A$
[cancel in pairs](../../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have).
To follow the arithmetic center of $A$, we divide the sum by $N_A$. Its change
in step toward $B$ has length

$$
\frac{N_A N_B}{N_A}\frac{1}{1+r^2}
=\frac{N_B}{1+r^2}.
$$

**The count in the falling atom cancels. The count in the source remains.**
Exchange the two atoms and the roles reverse.

Suppose there are 1,000 Entities per unified atomic mass unit on average. Here
are some hypothetical counts close to what that assumption would give for
[rubidium-87](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Rb)
and
[tungsten-184](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=W).

| Atom         | One specimen | Another specimen |
| ------------ | -----------: | ---------------: |
| Rubidium-87  |       86,909 |           86,910 |
| Tungsten-184 |      183,950 |          183,951 |

Either rubidium atom would fall the same way toward the same tungsten atom in
this approximation. For a whole cylinder, the counts can vary from atom to atom
as long as we keep track of how many Entities there are in each part of the
cylinder. The experiment below gives us no evidence that atoms of the same
isotope actually vary this way.

We later [tested the size of these example counts](counting_ions.md). They are
too small if a single proportionality between inertia and count also holds for
individual ions in a magnetic field.

## Where does the measured strength of gravity enter?

Suppose the Observer adds one mark every Planck time $t_P$. Let $h$ be the
distance between successive marks in meters. Write $R$ for the separation of the
atoms in meters, so $r=R/h$. To get the acceleration of $A$ toward $B$, multiply
the change in step by $h$ and divide by $t_P^2$.

$$
a_A = \frac{h}{t_P^2}\frac{N_B}{1+(R/h)^2}
    = \frac{N_B h^3}{t_P^2(R^2+h^2)}.
$$

Let $n$ be our assumed average number of Entities per kilogram. For a compact
source of mass $M$ at $R\gg h$, this gives

$$
a_A \approx \frac{n h^3}{t_P^2}\frac{M}{R^2}.
$$

**Here is where we used a measurement.** We set the coefficient of $M/R^2$ equal
to the measured gravitational constant $G$. Using the
[CODATA values for $G$, the Planck time and the atomic mass unit](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45)
and our example count gives

$$
h=\left(\frac{G t_P^2}{n}\right)^{1/3}
\approx 6.855\times10^{-43}\ \mathrm{m}.
$$

This calibrates the ruler for our chosen count. We haven't derived $G$ or
established a minimum length.

## What happens when we move the cylinders?

In [the 2014 experiment](https://arxiv.org/pdf/1412.7954#page=4), Rosi and
colleagues launched two clouds of rubidium atoms. They moved 24 tungsten alloy
cylinders between two arrangements and measured how much the difference in phase
between the two clouds changed. The
[2015 experiment](../../rules/gravity_and_the_present.md#would-the-middle-cloud-leave-the-midpoint)
used three clouds and asked a different question.

The team measured a total change of $0.547870(63)$ radians. They
[attributed 97.0%](https://arxiv.org/pdf/1412.7954#page=5) to the cylinders,
2.8% to the supports and 0.2% to other moving parts. We modeled just the
cylinders, so the comparison is with their estimate of the cylinders' share.

| Change in phase                                        | Radians |
| ------------------------------------------------------ | ------: |
| Estimated cylinder contribution, $0.970\times0.547870$ |  0.5314 |
| Our calculation using the two projections              |  0.5303 |

**Our result is about 0.21% low.** That is a rough check of the calculation
after calibration. At these distances the Rule gives practically the same
acceleration as the inverse-square law. The comparison cannot distinguish the
two or establish that the proposed projections occur.

## Can we discover the count from this experiment?

Try eight times as many Entities in every atom and halve the gap between time
marks. The factor that determines the distant attraction stays the same.

$$
(8n)(h/2)^3=nh^3.
$$

We repeated the calculation with those changes. The phase agreed to within
$10^{-12}$ radians. The exact equation still contains $h^2$ in the denominator,
but even the nearest part of a cylinder was centimeters away from the atoms.

So the experiment can constrain the combination $nh^3$ for a given tick
duration. It can't tell us separately how many Entities make up an atom and how
long a gap on the time ruler is in meters.

## Reproducing the calculation

Our assumed count gives $3.11\times10^{32}$ Entities in the 516 kg of cylinders.
We spread them uniformly through the cylinders and used the
[reported dimensions and positions](https://arxiv.org/pdf/1412.7954#page=5), one
parabolic trajectory per cloud and the
[160 ms pulse spacing](https://arxiv.org/pdf/1412.7954#page=8). For the phase we
used the ideal
[three-pulse response](https://www.nature.com/articles/s41467-018-03040-2) with
a
[rubidium wavelength of about 780.24 nm](https://ohmori.ims.ac.jp/wp-content/uploads/2023/05/5.4-Rubidium-87-D-Line-Data.pdf#page=15).

For each arrangement we average the vertical pull of the cylinders over each
trajectory, giving the greatest weight to the middle of the pulse sequence. We
take the difference between the clouds and then the difference between the
arrangements. We keep the trajectories fixed in this comparison and leave out
the spread of the clouds, recoil, finite pulse duration, variations in cylinder
density and details of detection.

<details>
<summary>Run the calculation with Python 3 and NumPy</summary>

```python
import numpy as np
from numpy.polynomial.legendre import leggauss

tick = 5.391247e-44
counts_per_kg = 1000 / 1.66053906892e-27
gap = np.cbrt(6.67430e-11 * tick**2 / counts_per_kg)


def phase(order, counts, h):
    x, w = leggauss(order)
    u, w = (x + 1) / 2, w / 2  # Integral over [0, 1].
    radius, height = 0.09990 / 2, 0.15011
    interval = 0.160
    k = 4 * np.pi / 780.24e-9

    # One cylinder, integrated over radius, half a turn by symmetry,
    # and height. The two rings on each level have six cylinders each.
    s, angle, z = np.ix_(u, np.pi * u, height * (u - 0.5))
    wr, wa, wz = np.ix_(w, w, w)
    weight = 2 * s * wr * wa * wz
    rings = [2 * radius, 2 * radius * np.sqrt(3)]
    lateral_sq = [
        b**2 + (radius * s)**2 + 2 * b * radius * s * np.cos(angle)
        for b in rings
    ]
    per_ring = 516 * counts / 4

    def acceleration(atom, levels):
        vertical = 0
        for center in levels:
            dz = center + z - atom
            for lateral in lateral_sq:
                r2 = lateral + dz**2
                vertical += np.sum(weight * dz / np.sqrt(r2) / (r2 + h**2))
        return vertical * per_ring * h**3 / tick**2

    def difference(levels):
        # Integrate the two halves of the triangular pulse response.
        total = 0
        for t, wt in zip(u, w):
            for time in (-interval * t, interval * t):
                lower = -9.81 * (time - 0.006)**2 / 2
                upper = lower + 0.328
                total += wt * (1 - t) * (
                    acceleration(upper, levels) - acceleration(lower, levels)
                )
        return total

    close = difference([0.040, 0.261])
    far = difference([-0.074, 0.377])
    return k * interval**2 * abs(close - far)


result = phase(18, counts_per_kg, gap)
reference = 0.970 * 0.547870
print("Ruler gap in meters", gap)
print("Calculated and estimated cylinder phases in radians", result, reference)
print("Percent difference", 100 * (result / reference - 1))
assert abs(result - phase(26, counts_per_kg, gap)) < 1e-9
assert abs(result - phase(18, 8 * counts_per_kg, gap / 2)) < 1e-12
```

</details>
