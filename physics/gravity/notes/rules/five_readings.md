# Can we count Entities by watching something fall?

> **[Proposed Rules](README.md)** · The inference about counts assumes additive
> inverse-square contributions in a specified source plane.

[Gravity](../../README.md) ·
[Source strength and inertia](../topics/strength.md)

_Research notes, December 20, 2026_

Put two material Entities at opposite ends of a diameter. Watch a probe fall
toward them from above the center. Could we tell if there were sixteen Entities
instead?

**We could get exactly the same answer at every height.** Move the probe
sideways and we can tell these two arrangements apart. In fact, with five exact
readings we can prove that the first arrangement contains exactly two Entities,
even if we start with no upper bound on the count.

![Five positions above a plane. Three lie on the central vertical line. The other two are over opposite ends of a diameter. The top view shows two possible sources on the same circle.](../figures/five_readings.svg)

_Figure 1._ Read at the five blue points. The solid and open circles on the
right are two different proposals for what is pulling on the probe.

## Why a whole line of readings can miss the count

Try the [original ruler Rule](original_ruler.md#the-proposed-rule) with a clock
gap equal to the original unit $U$. A companion a distance $R$ away adds
$U^3/R^2$ to the step toward it.

Now consider another possible universe. Keep our laboratory distances and the
number of ticks between readings the same. Let the original ruler be half as
long. Put eight distinct Entities in place of each one. Keep them at the same
height and at the same distance from the central vertical line. We can spread
them around a circle or put them very close to the original point.

From anywhere on the line, all eight have the same distance and vertical
direction component as the original. Each contributes one eighth as much.

$$
8(U/2)^3=U^3.
$$

This works separately for every source Entity off the axis. It survives vertical
translations of the source and averaging along a prescribed vertical flight.
With opposite pairs the sideways pulls cancel as well. Even ideal
[cloud readings on the central line](../traditional/laboratory/third_setting.md)
leave this ambiguity.

## What to measure

For the count below, assume a nonempty finite source held in one **known
plane**. We don't know where the Entities are in that plane. Measure lengths in
units of the radius drawn in Figure 1. We choose this laboratory length freely.

At each location measure the downward contribution of this source alone to a
point probe's first change of step. Subtract the background. A common positive
gain is fine. We assume addition of the pair contributions and the inverse
square. These are ideal measurements of the field at specified points. The
tungsten cylinders extend through many planes.

Call the three central readings $Y(h)$, where $h$ is the height in the drawing.
Call the other two $L$ and $R$. For the pair in Figure 1 we predict the
following ratios.

| Probe position         | Reading divided by $Y(1)$ | Approximately |
| ---------------------- | ------------------------: | ------------: |
| Center at height $1/2$ |            $4(2/5)^{3/2}$ |       1.01193 |
| Center at height $1$   |                       $1$ |             1 |
| Center at height $2$   |            $2(2/5)^{3/2}$ |       0.50596 |
| Left at height $1$     |     $\sqrt 2(1+5^{-3/2})$ |       1.54070 |
| Right at height $1$    |     $\sqrt 2(1+5^{-3/2})$ |       1.54070 |

### Three readings put every Entity on the circle

Take an Entity at $(x,y)$ in the plane. Write $s=x^2+y^2$. From height $h$ the
distance is $\sqrt{s+h^2}$. Multiply the inverse square by the vertical fraction
of the pull. Apart from our common factor, this gives

$$
\frac{h}{(s+h^2)^{3/2}}.
$$

Divide each central reading by what this expression gives for a point on the
circle, $s=1$. Call the result $Q(h)$. The table gives the same $Q$ at all three
heights.

Each Entity contributes to $Q$ in proportion to

$$
\left(\frac{1+h^2}{s+h^2}\right)^{3/2}
= [1+(s-1)t]^{-3/2},
\qquad t=\frac{1}{1+h^2}.
$$

Our three heights give $t=4/5,1/2,1/5$. **The middle value is exactly halfway
between the others.** If $s=1$, the contribution stays constant. Otherwise its
middle value is strictly below the average of its neighbors, since $v^{-3/2}$ is
strictly convex for $v>0$.

An Entity inside the circle and one outside it both give a shortfall. Adding
them cannot eliminate it. Equality of the three $Q$'s therefore puts every
Entity on the circle.

### Two more readings put them at the ends of a diameter

The two sideways probes are directly above $(-1,0)$ and $(1,0)$. For an Entity
on the circle, the squared distances to them are $3+2x$ and $3-2x$. Its
contribution to the sum of their readings is proportional to

$$
(3+2x)^{-3/2}+(3-2x)^{-3/2}.
$$

The largest possible sum occurs at either end of the diameter. The expression
has the same value at $x=-1$ and $x=1$ and is strictly convex between them. The
table gives exactly this maximum per contributor, since every point on the
circle contributes equally to $Y(1)$.

Thus every Entity is at one endpoint or the other. If only one endpoint were
occupied, the nearer probe would give a larger reading. The two readings agree.
Both endpoints are occupied. By
[Non-Coincidence](../../../../space/space_from_reason_alone.md#47-non-coincidence)
each can hold only one Entity.

**That counts two.** We used no absolute strength of gravity in the argument.

## What if the readings are only close?

In the top view of Figure 1 the sixteen points have coordinates

$$
\left(\pm\frac{k^2-1}{k^2+1},\ \pm\frac{2k}{k^2+1}\right),
\qquad k=2,3,4,5,
$$

using both signs independently. The three central readings agree exactly with
the pair when we halve $U$. Either sideways reading is about **32% smaller**.
Now move the sixteen points toward the ends of the diameter.

| Four values of $k$     | Either sideways reading divided by $Y(1)$ | Fractional shortfall from the pair |
| ---------------------- | ----------------------------------------: | ---------------------------------: |
| 2, 3, 4, 5             |                                1.04664914 |                              0.321 |
| 20, 30, 40, 50         |                                1.53114695 |                            0.00620 |
| 200, 300, 400, 500     |                                1.54060809 |                          0.0000627 |
| 2000, 3000, 4000, 5000 |                                1.54070370 |                        0.000000627 |

All sixteen positions remain distinct. There is no smallest permitted separation
in this construction. For any finite list of probes a positive distance from the
source, the contributions vary continuously as these groups shrink. We can get
within **any positive error allowance** of the pair at every probe on that list.

We can still learn about the distribution. Suppose we know independently that
the source lies on the circle. Put

$$
g(x)=\sqrt 2\left[(3+2x)^{-3/2}+(3-2x)^{-3/2}\right].
$$

Then $(L+R)/(2Y(1))$ is the average of $g(x)$ over the Entities. For every one
with $|x|\le 0.8$, the shortfall is at least $g(1)-g(0.8)\approx 0.544$. If the
average is within $0.01$ of the maximum, at most **1.84%** of the Entities can
be in that region. This bounds where the material is even while its total count
remains open.

An independent limit on how tightly matter can cluster would change what a
laboratory could infer. Such a limit could come from a Rule about matter. The
original ruler alone gives us none.

## Checks

[FiveReadings.lean](../checks/FiveReadings.lean) proves the normalization, the
two strict inequalities and the equivalence between the three comparison
conditions and exactly the two endpoints. The formal statement uses a finite set
of positions and cancels the common gain. Exact real readings are a mathematical
idealization. This does not construct a physical instrument or give the Observer
an operation for reading an arbitrary real number.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/FiveReadings.lean
```

The numerical comparison uses Python 3.

```python
from math import sqrt


def g(x):
    return sqrt(2) * ((3 + 2*x)**-1.5 + (3 - 2*x)**-1.5)


for scale in (1, 10, 100, 1000):
    ks = [scale*k for k in (2, 3, 4, 5)]
    result = sum(g((k*k - 1)/(k*k + 1)) for k in ks) / 4
    print(ks, result, 1 - result/g(1))

print("Bound on the fraction in the middle", 0.01 / (g(1) - g(0.8)))
```
