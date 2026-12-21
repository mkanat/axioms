# Which end of the swing pulls harder?

> **[Traditional physics and experiments](../README.md)** · The observed swing
> tests a distance law through a mechanical response model.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

_Research notes, December 20, 2026_

Vibrate one gold sphere a few micrometers toward and away from another. Move the
first sphere farther away. Keep the vibration the same. **How much less does the
second sphere respond?**

[Herbst and colleagues, Figure 4c](https://arxiv.org/pdf/2611.08619#page=5) give
us fifteen measurements. They measured the part of the force varying at the
drive frequency, with a sign determined by its phase. A positive reading means
that the pull is stronger at the near end. A steady pull from the Earth doesn't
oscillate at that frequency.

![Response versus center separation for the fifteen measurements. The curve for inverse-square attraction follows the decline. The horizontal line for a constant response misses both ends.](../../figures/gold_spheres.svg)

_Figure 1._ Our plot of the measurements in the November 2026 preprint. We read
the points and error bars from the authors' vector figure and added the radii to
their surface distances. The two lines are our calculations. Each gets one
overall scale from the data. This compares **shapes**. We can also
[set the strength using helium and deuterium](../cosmology/abundances.md#try-gold-instead)
and test the height of the curve.

## What the sign alone tells us

Imagine the source above the detector. Lift it a little farther away. Each line
from a detector Entity to a source Entity gets exactly the same added vertical
component. If the Rule takes a fixed positive fraction of each line, every pair
adds to the upward pull. **The far end pulls harder.** We assume the measured
force follows the sum of the changes of step with the same positive gain
throughout, once we account for the detector's motion.

In symbols, write the vertical component of each line as $R+d_{ij}$ with $R$ the
center separation. The offsets $d_{ij}$ stay fixed during the movement. With
fixed fractions $c_{ij}>0$, the total along the line of motion has the form

$$
F(R)=\sum_{ij} c_{ij}(R+d_{ij})=B+CR,\qquad C>0.
$$

Taking the mean for the detector changes neither sign. The argument allows
unequal numbers of Entities, arbitrary rigid shapes and different fractions for
different pairs. If we repeat the motion first, the varying part uses twice the
present displacement less the preceding one. For a sinusoidal drive with angle
$\delta$ per tick this multiplies the in-phase part by $2-\cos\delta>0$. The
sign problem remains.

At the closest setting we read about **$+11.7\pm1.3$ attonewtons** from the
plot. For [counting gaps](../../rules/counting_gaps.md) or
[either version of equal shares](../../rules/equal_shares.md), some counts must
therefore change **within a swing**, if the two rigid spheres account for the
signal. Changing the count only between runs will not do.

This gives a rough size test. The nominal radii are 0.250 and 1.02 mm. The
closest mean surface gap is about 0.287 mm and the vibration amplitude is 0.0025
mm. No pair in the ideal spheres can get farther apart during this run than

$$
0.287+2(0.250+1.02)+0.0025\simeq 2.83\ \mathrm{mm}.
$$

The first possible count change is just beyond $h$ for counting gaps and just
beyond $2h$ for equal shares. Hence we need $h$ below about 2.8 mm or 1.4 mm
respectively, **in this model of the experiment**. These are necessary
conditions only. They say nothing about a minimum length in space.

## What to multiply the readings by

Let $z$ be the vibration amplitude. For a fixed detector and a sinusoidal source
the signed response to an instantaneous pull $F$ is

$$
H(R)=-\frac1\pi\int_0^{2\pi} F(R+z\cos t)\cos t\,dt.
$$

The minus sign makes the near end positive. The fixed-fraction prediction is
$-Cz$. For $F(r)=K/r^2$ we get

$$
H(R)=\frac{2Kz}{(R^2-z^2)^{3/2}}.
$$

For example, differentiate the integral of $1/(R+z\cos t)$ over a turn,
$2\pi/\sqrt{R^2-z^2}$, with respect to $z$. For spherical bodies the
inverse-square field outside is the same as for point centers. Here we assume
fixed spherically symmetric distributions in three dimensions.

**Multiply each reading by $(R^2-z^2)^{3/2}$.** An inverse-square pull gives the
same answer every time. To high accuracy here this just multiplies by $R^3$. The
extra power comes from measuring the change in the pull.

## What the data say

Let $Y_i$ be either the original reading or the multiplied reading. Apply the
same multiplier to the plotted half-bar to get $s_i$. Take the mean $\bar Y$
with weights $w_i=1/s_i^2$ and add up $w_i(Y_i-\bar Y)^2$.

| Hypothesis                                                | What should be constant? | Sum for 14 remaining degrees of freedom |
| --------------------------------------------------------- | ------------------------ | --------------------------------------: |
| Same fractions across the scan, even allowing either sign | $H$                      |                                   101.5 |
| Inverse-square attraction                                 | $H(R)\,(R^2-z^2)^{3/2}$  |                                    10.0 |

The first shape misses the decline. The second fits well. A common change of
force units or gain cancels out of both sums. No conversion from Entities to
kilograms enters.

For the [present projection](../../rules/gravity_and_the_present.md) the
multiplied readings should **rise** with distance. How much they rise depends on
$h$. Using $\bar R$ with the same weights, the signed trend in nominal standard
errors is

$$
\frac{\sum_i w_i(R_i-\bar R)(Y_i-\bar Y)}
{\sqrt{\sum_i w_i(R_i-\bar R)^2}}\simeq -1.16.
$$

The slight downward trend is too small to distinguish a flat line from a small
rise. At sufficiently small $h$ the projection approaches the inverse-square
shape as closely as we like.

This is an approximate check. We treated the displayed half-bars as independent
standard errors. We have no full covariance matrix or raw time traces here. The
authors located the alignment using an inverse-square model and report about a
3% difference between the source's vertical and horizontal axes. Vibration of
the supports, internal motion and contributions from the rest of the apparatus
would need their own treatment in a full fit.

## Why the projection predicts a rise even for extended spheres

For points the projection has $F(r)=K/(r^2+h^2)$. The useful quantity is the
slope when we plot the pull against inverse squared distance,

$$
W(r)=\frac{dF}{d(1/r^2)}=-\frac{r^3}{2}F'(r).
$$

For points this is $Kr^4/(r^2+h^2)^2$, increasing with $r$. Here is why
averaging over the two spheres preserves that conclusion outside contact.

As in the
[orbital calculation](../early_rules/turning_points.md#4-does-treating-a-collection-as-a-point-cause-the-sign),
average over the offsets between constituents. Let $F$ now denote the resulting
inward pull, $\mu=r^2F$ and $D$ the negative divergence of the inward vector
field. Then $\mu'=r^2 D$. Differentiating gives

$$
W=\mu-\frac{r\mu'}2,\qquad W'=-\frac{r^2}{2}(rD)'.
$$

For a point, $D_0(s)=2Kh^2/[s(s^2+h^2)^2]$. Average first over all directions of
one offset of length $b$, with $0<b<r$. Changing the angle variable to the
distance $s$ gives

$$
rD_b(r)=\frac{1}{2b}\int_{r-b}^{r+b}sD_0(s)\,ds.
$$

The integrand decreases strictly. Sliding the interval to the right decreases
the average. This holds at $b=0$ by continuity. Averaging over any distribution
of offset lengths preserves the decrease, so $W'>0$.

Integration by parts in $H$ shows that $H(R)\,(R^2-z^2)^{3/2}/(2z)$ is a
weighted average of $W(R+z\cos t)$ with weights proportional to
$\sin^2 t/(R+z\cos t)^3$. The normalization follows by taking $W=1$ in the
inverse-square calculation. The fifteen ranges $[R-z,R+z]$ do not overlap. Every
value averaged at the next distance is larger than every value at the previous
distance.

This also gives a check for a direct force trace such as
[the experiment by Westphal and colleagues](https://arxiv.org/pdf/2009.09546#page=3).
Choose three distances so $1/R_2^2$ is halfway between $1/R_1^2$ and $1/R_3^2$.
For inverse square the middle pull is halfway between the other two. For
projection it is above halfway, since the slope decreases as $1/R^2$ increases.
A constant background cancels in this comparison. The
[published data statement](https://www.nature.com/articles/s41586-021-03250-7#data-availability)
offers the records on request. We have not applied that test to their trace.

## Reproducing the comparison

[The calculation](../../checks/gold_spheres.py) uses Python 3 and the standard
library. Run it from the repository root.

```sh
python3 physics/gravity/notes/checks/gold_spheres.py
```

To check all fifteen transcriptions, pass the path to the original
`fig4_results.pdf` from the
[authors' source](https://arxiv.org/src/2611.08619v1) as an additional argument.
The check reads the endpoints and centers of the error bars. The printed digits
preserve drawing coordinates, with no claim to additional experimental
precision.

[Back to the experiments](../early_rules/existing_experiments.md)
