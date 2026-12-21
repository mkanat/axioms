# Can two echoes tell us how hard the cloud pulls?

> **[Traditional physics and experiments](../README.md)** · Echoes measure the
> cloud through a model of light travel and gravitational collapse.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

Stand at the center of a perfectly round cloud of falling particles. The
particles pass no pressure to one another. A mirror falls with the outermost
particles. Send a flash out to the mirror and reflect it outward again each time
it comes back to you.

Start your counter at zero. Suppose the flash returns at **488** and **784**.
When should it come back a third time?

Our answer is **936**, if those readings are exact. If all we know is the first
whole tick on which each return has been detected, the third report can be
anywhere from **934 to 938**.

This is a thought experiment. It gives us a way to ask how much of gravity we
can express with a finite Rule. We'll use a uniform, transparent cloud falling
as if it had started at rest infinitely far out. Ignore the effect of the light,
mirrors and measuring apparatus on the fall. Take an isolated cloud with empty
space outside and zero cosmological term. These assumptions matter to every
number below.

## What step is being repeated?

Draw a sphere through a particular falling particle, centered on the cloud.
Follow that same layer of matter. Call the radius $R$. A circumference along a
great circle measures $2\pi R$. Use the gap between successive marks on the
[time ruler](../../rules/original_ruler.md) as the length unit, with a reference
light speed of one gap per tick. A gap can be subdivided.

Try this Rule for the fall.

> Take the square root of the volume inside the layer. Repeat its last change.

The spatial readings at one mark are Euclidean in the falling description we are
using. Drop the common volume factor $4\pi/3$. Write $X=R^3$ and $Y=\sqrt{X}$.
At the newest mark $n$ we require

$$
\boxed{Y_{n+1}=2Y_n-Y_{n-1}}.
$$

A decrease from 12 to 9 gives 6 next. The volumes go from 144 to 81 to 36 in our
units. The radius loses more on the second step, even though $Y$ loses exactly
three both times.

There is physics in the choice of what to repeat. For a smooth motion at
constant rate in $Y$,

$$
\frac{dR}{dn}=-\sqrt{\frac{2m}{R}},
\qquad
\frac{d^2R}{dn^2}=-\frac{m}{R^2},
\qquad
m=\frac{2}{9}(Y_{n-1}-Y_n)^2.
$$

The two observations give the strength $m$ of everything enclosed. The
[calculation](cloud_calculation.md) shows how this particular repetition follows
from the [proposed law for falling probes](falling_probes.md). It continues to
work when the density varies from layer to layer, until the layers cross or
reach the center. A cloud released from rest at a finite radius already needs a
different Rule.

For the outermost layer call the strength $M$. This same $M$ sets the motion of
a planet outside. We have a way of comparing two experiments without looking up
$G$. Predicting $M$ from a list of the particles would still require a
[rule for the strength of a source](../strength/source_strength.md).

## The flash

Suppose the particles would all reach the center at the same reading $F$. Write
$u=F-n$ for the countdown. The radius of the surface then satisfies

$$
R_s^3=\frac92 M u^2.
$$

Inside, the falling particles move inward at $2R/(3u)$. A light signal gains one
gap per tick relative to the particles it passes. On its way out its radius
therefore changes at $1-2R/(3u)$. Divide the radius by $u^{2/3}$ and the
contribution from the infall cancels. The flash gains exactly three times the
decrease in $\sqrt[3]{u}$ in this new measure.

Put $c=\sqrt[3]{M/6}$ just in this calculation. The surface is at $3c$ in the
new measure. Each trip between the center and the mirror, in either direction,
uses up **the same amount $c$ of the cube root of the countdown**.

![Two central flashes and one reflection in a cloud. The first flash reaches the falling surface at tick 37 and returns at tick 56. The second reaches radius 12 at tick 56 and stays there.](../../figures/collapsing_cloud.svg)

_Figure 1._ Here we chose $M=6$ and $F=64$ so the first countdown has cube root
four. It drops to three on first contact, then two on return. At that instant
another flash, sent from the center at 37, just reaches the surface. If allowed
to pass through the mirror, it stays at radius 12 in the empty exterior. A flash
sent even a little earlier can escape.

At the surface a ray can get away to large distances only if $R_s>2M$ at
contact. In the empty exterior its outward rate is $1-\sqrt{2M/R}$. The surface
reaches $2M$ when $u=(2c)^3$. Allow another $c$ in the cube root for the outward
trip. The last possible emission is bounded by

$$
\boxed{F-n_{\mathrm{send}}>(3c)^3=\frac92 M}.
$$

Equality gives the flash that stays at $2M$. The mirror can still receive later
flashes. Seeing a flash arrive and having it escape are different tests. This
prediction uses the assumed future of the cloud and exterior.

## Work backward from the returns

Return to the larger example. Count from emission. Let $x$ be the initial cube
root of the countdown divided by $2c$. Let $K=(2c)^3=4M/3$. At return number $j$
we have

$$
n_j=K\big[x^3-(x-j)^3\big],\qquad j<x.
$$

This also tells us when to stop using the equation. A return at the instant all
the matter reaches the center is outside our calculation.

Let $a=n_1$ and $b=n_2$. The shortening of the round trip is $d=a-(b-a)=2a-b$.
Expand the two cubes. Then

$$
d=6K(x-1),\qquad
12K^2-6bK+d^2=0.
$$

Two completed returns require $x>2$, which gives $4K<b$. That picks the smaller
root. The first two readings give $d=192$, $K=8$, $x=5$. Thus we infer **$M=6$
and $F=1000$**. Now we can make several predictions.

| What to look for                                  | Prediction |
| ------------------------------------------------- | ---------: |
| Third return, $3(b-a)+6K$                         |        936 |
| Fourth return                                     |        992 |
| Last whole tick at which a new flash could escape |        972 |
| Surface reaches radius $2M=12$                    |        992 |
| Fifth return before the focus                     |       None |

There is a simple check on a longer run. The third difference of any four
consecutive readings, including the initial emission if appropriate, must be
$6K=8M$. Even the ratio of the first two round-trip delays suffices to predict
the ratio of the next two. No conversion to seconds is needed.

## What could a finite Observer decide?

[The finite construction](cloud_calculation.md#the-change-at-the-newest-mark)
updates volume records and decides whether each signal has arrived. All its
numbers can be rational even when the physical radius is irrational. Its
predictions at the marks agree exactly with the continuous calculation under the
stated assumptions.

There is a cost. The construction lets a point record a volume. If we insist
that the bare distance of that point from the center be the physical radius, the
[first step in Figure 1 is already impossible](cloud_calculation.md#could-the-marker-itself-be-at-the-physical-radius)
from rational squared distances with the allowed finite decisions.

This leaves two separate questions. Which arrangements make rods and receivers
read the quantities in these calculations? Can Rules on the constituents of
matter produce those arrangements in general? An exact calculation of echoes in
this special cloud answers neither.

[Derivation and limits](cloud_calculation.md) ·
[Reproduce the calculations](../checks/cloud.md) ·
[Sources](../verification.md#the-falling-cloud)
