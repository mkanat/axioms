# Could gravity come from the creation of the present?

[Gravity](../../README.md) · [The present and finite Changes](README.md)

_Research notes, December 20, 2026_

Suppose two Entities have been sitting still. The Observer adds one point to the
end of the time ruler. Before either Entity moves, what can the Observer ask
about the pair that it couldn't ask a moment ago?

> Gravity could be a consequence of the difference between relating two things
> to the same present and relating them to successive presents.

## What happens at a tick?

Take the
[time ruler](../../../../time/relational_foundations_of_observable_time.md) and
make two physical assumptions.

1. The Observer adds one point to the ruler every Planck time. The last point is
   the present.
2. Creating the new present causes the other deterministic Rules to act. Each
   Rule concerns the relationships of existing points and their Collections to
   that last point.

One tick can involve many Changes. Call the previous mark $P$ and the new one
$T$. Let $h=PT$ in a drawing. The time ruler gives us equal gaps. Choosing a
duration for a tick leaves open how large one of those gaps is compared with,
say, the separation of two atoms. We assume no special role for the Planck
length and no minimum distance.

## The new question

Take two material Entities $A$ and $B$. With $P$ as the last mark, we could
already form $(P,A)$ and $(P,B)$. Now we can also form $(T,A)$ and $(T,B)$.

Use the arrangement from
[Section 9 of Gravity from Similarity](../../../gravity_from_similarity.md#91-how-to-keep-a-position),
where the time ruler is perpendicular to the space in which the bodies move.
Each Collection acts at the midpoint of its two members. The four midpoints form
a rectangle.

```text
    (T,A) ───────────── (T,B)
      │               ╱   │
      │            ╱      │
      │         ╱         │
      │      ╱            │
      │   ╱               │
    (P,A) ───────────── (P,B)
```

We use the same positions of $A$ and $B$ in both rows. In particular, $(P,A)$
uses $A$ where it is now. We need no record of where $A$ was a tick ago to ask
this question.

> Is $(T,B)$ more similar to $(T,A)$ or to $(P,A)$?

It always favors $(T,A)$. The top edge is shorter than the diagonal. But imagine
sliding $B$ farther and farther away. The rectangle gets wider while its height
stays the same. **The top edge and the diagonal become almost equal in length.**

Why include $P$ at all? We can already recover the separation of $A$ and $B$
from their relationships to $T$ alone. The midpoint identity gives

$$
AB^2=2TA^2+2TB^2-4T(A,B)^2.
$$

We could replace $T$ with any other point and get the same answer. Using two
successive marks lets us compare that separation with the size of one tick on
the ruler.

## How much difference does one tick make?

Write $r=AB$. The top edge has length $r/2$, the height is $h/2$ and the
diagonal has length $\sqrt{r^2+h^2}/2$. By Pythagoras we can ask what fraction
of the squared diagonal comes from the height.

$$
S(r)=1-\frac{(\text{top edge})^2}{(\text{diagonal})^2}
    =1-\frac{r^2}{r^2+h^2}
    =\frac{h^2}{r^2+h^2}.
$$

The Similarity question gives a preference. Choosing this particular fraction to
measure the effect of the new mark is our first guess at a physical Rule.

| Separation |   $S(r)$ |
| ---------: | -------: |
|        $h$ | 0.500000 |
|       $2h$ | 0.200000 |
|      $10h$ | 0.009901 |
|      $20h$ | 0.002494 |
|     $100h$ | 0.000100 |
|     $200h$ | 0.000025 |

At large separations, doubling the distance nearly quarters the fraction. For
$r\gg h$ we have $S(r)\approx h^2/r^2$. At very small separations the fraction
approaches one.

## How long a step does the rectangle give us?

Our first guess was to give each Entity an extra step of length $\lambda h S(r)$
toward its companion. We put in $\lambda$ so we could adjust the strength of the
attraction. Can we get a length directly from the drawing?

1. Take the full step from $P$ to $T$ on the time ruler. Project it onto the
   direction of the diagonal from $(P,A)$ to $(T,B)$.
2. Project the result back onto the direction of the time ruler.

Both projections use the same angle. Each multiplies the length by the ratio of
the rectangle's height $h/2$ to its diagonal $\sqrt{r^2+h^2}/2$. Starting with
the full ruler gap $h$, we get

$$
h\cdot\frac{h}{\sqrt{r^2+h^2}}
 \cdot\frac{h}{\sqrt{r^2+h^2}}
=\frac{h^3}{r^2+h^2}
=hS(r).
$$

The fraction of the original step that survives both projections is exactly
$S(r)$ from the table. Once we choose this construction, we have a length with
no adjustable multiplier. The result still points along the time ruler. We need
a physical Rule to say what the Entities do with that length.

## How would that make anything fall?

> Each time the Observer creates a new present, let each material Entity
> continue its previous step. For every other material Entity, add a step toward
> it of the length given by the two projections.

Take all the contributions from the same arrangement, before moving anybody. If
$x_i$ is the current position of Entity $i$ in a drawing and $r_{ij}$ is its
distance from $j$, the proposed change in its step is

$$
\Delta^2 x_i
=\sum_{j\ne i}
  \frac{h^3}{r_{ij}^2+h^2}
  \frac{x_j-x_i}{r_{ij}}.
$$

The last factor points toward $j$ and has length one. As in
[the original paper](../../../gravity_from_similarity.md#6-the-rule-at-any-reading),
$\Delta^2 x_i$ is the next step minus the previous step. A body can be moving
away from its companion even as its step changes toward it.

Measure every position and distance in units of one ruler gap. In these units
$h=1$ and the equation becomes

$$
\Delta^2 x_i
=\sum_{j\ne i}\frac{x_j-x_i}{r_{ij}(1+r_{ij}^2)}.
$$

**It matters what we take a fraction of.** For distant companions the added step
has length approximately $h^3/r^2$. If we took the same fraction of the gap
between the bodies, the result would fall off as $1/r$. The inverse square
depends on both choices in the Rule.

### What if the rectangle is a square?

Release just two material Entities from rest, one ruler gap apart. Now $r=h$ and
$S(h)=1/2$. Each takes a step of $h/2$ toward the other. **Both would arrive at
their common midpoint on the first tick.** Non-Coincidence forbids that outcome.
Although the added step stays bounded by $h$ however close the Entities get, the
Rule still needs a way to handle collisions.

### What counts as a companion?

An atom is itself a Collection. We sum over the individual material Entities
that make up the atoms, counting each once. The marks on the time ruler and the
records of earlier positions have separate jobs.

Exchange $i$ and $j$ in the equation. The size of the contribution stays the
same and the direction reverses. So all the internal contributions cancel when
we add up the changes in the steps of an atom's constituents. To get the change
in the step of their arithmetic center we divide the remaining sum by the number
of constituents.

This preserves the
[argument about inertia](../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have).
In a uniform external field, twice as many constituents receive twice the total
contribution and we divide by twice the number. Their center falls just as fast.

## Would the middle cloud leave the midpoint?

Put a single source to one side of three equally spaced probes. Release the
probes from rest and consider just the source's contribution to the first step.

```text
    Source ───── A ───── B ───── C
             d       d       d
```

For $d\gg h$, the three steps toward the source are approximately in the
proportions $1,1/4,1/9$. The midpoint of $A$ and $C$ moves by the average of the
two outer steps, $(1+1/9)/2=5/9$. The middle probe moves only $1/4$. **The
midpoint moves farther toward the source than the middle probe does.**

We can detect the departure with two questions asked from the present itself.
Write $M=(A,C)$.

1. Does $T$ tie $B$ with $M$?
2. Does $T$ tie $B$ with $(B,M)$?

Both ties hold exactly when $B$ and $M$ occupy the same position. If $B$ and $M$
are distinct and equally far from $T$, the midpoint of the chord between them
lies closer to $T$ than either end.

### How large an effect do we have to explain?

[Rosi and colleagues (2015)](https://arxiv.org/pdf/1501.01500#page=2) used three
clouds of rubidium atoms and 24 tungsten alloy cylinders arranged around the
apparatus. Their interferometers measured average gravity gradients. For the
cloud spacing $d=0.3098$ m, the
[measured gradients](../experimental_benchmarks.md#an-experiment-we-can-describe-with-our-midpoint-construction)
give us the following target for the vertical accelerations of the cloud
centers.

$$
\left|a_B-\frac{a_A+a_C}{2}\right|
=\frac{d}{2}|\gamma_2-\gamma_1|
\approx 6.71\times10^{-7}\ \mathrm{m/s^2}.
$$

What would that mean for a single tick? Let $D$ be the signed vertical
displacement of $B$ from the midpoint. If the measured effect accumulated
smoothly at that rate, the
[Planck time](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45)
$t_P\approx 5.391247\times10^{-44}$ s would give

$$
|\Delta^2 D|
\approx \left|a_B-\frac{a_A+a_C}{2}\right|t_P^2
\approx 1.95\times10^{-93}\ \mathrm m.
$$

That change in the step is about $6.30\times10^{-93}$ of the cloud spacing. The
experiment constrains the accumulated effect over the measurement interval. It
leaves open how the effect is distributed among ticks.

The example with one source explains how a midpoint can fail. To predict the
measurement we would need to relate the source masses to their constituents, sum
the contributions in the actual arrangement, include the surroundings and
average over the motions of the clouds.

## What remains open?

- Why would the Observer perform these two projections? Can we derive them and
  the direction of attraction from a more fundamental Rule about Similarity and
  the creation of the present?
- Can we express the proposed change in step using finitely many permissible
  Similarity decisions, as we did for the original Rule?
- What fixes $h$ relative to material separations? Rescaling the whole drawing
  preserves the rectangle's shape. Changing only the spacing of the time marks
  changes the prediction. To predict the attraction of a measured mass, we also
  need to know how many material Entities make it up.
