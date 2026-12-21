# How far back would the comparison have to go?

> **[Traditional physics and experiments](../README.md)** · The interval of
> earlier motion is inferred through an assumed orbital signal model.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The [round trip](round_trip.md) compares the present with a picture from $2j$
ticks ago. What if we use the one from $j$ ticks ago? Or $3j$?

Within the **short equation**, the early timing points to two. We can tell this
without knowing either Entity count, the length of either ruler or the duration
of a tick. The result depends on which terms we keep.

## Leave the number open

Write $m$ for the number of legs of length $j$. Use the picture from $mj$ ticks
ago with the same weight $M/j^2$. The
[sum of the squared differences](return_calculation.md#where-the-circle-enters)
now has $x=2m\omega$. For fixed $m$ in the limit of many ticks per orbit its
leading value is $2\pi m y^{3/2}$. That gives

$$ H_m(y)=1+3y-2\pi m y^{3/2}. $$

We can ask the
[three free coefficients](predicting_the_signal.md#one-pair-of-counts-for-all-four-doublings)
what value of $m$ the recording favors. If $K(q)=A+Bq^{2/3}+Cq$ and
$Y=y(50\ \mathrm{Hz})$, then $B=3AY$ and $C=-2\pi m A Y^{3/2}$. Eliminate $Y$ to
get

$$ \boxed{m=\frac{-3\sqrt 3\, C\sqrt A}{2\pi B^{3/2}}}. $$

| Recording, 25 to 400 Hz |     $A$ |    $B$ |    $C$ | Inferred $m$ |
| ----------------------- | ------: | -----: | -----: | -----------: |
| GW170817                | 2658.43 | 139.37 | −79.45 |        2.059 |
| GW190425                | 1850.13 | 121.98 | −74.44 |        1.965 |

We let the coefficients vary continuously in this check. We already knew the
timing when we proposed the round trip. In the
[96 trials with simulated signals](../checks/returns.md#how-many-legs-fit) we
put in $m=2$ and got back values from 1.91 to 2.12 for GW170817. These are
recovery examples using the same six noise records.

## Could another whole number work with different counts?

We can use just the early ratio $R(25)$ and the first duration. Require that the
first duration be below 78 seconds and that the orbit remain on the stable
branch through 400 Hz.

Let brackets denote the average over $1/2\le q\le1$ weighted by $q^{-11/3}$. Put

$$
s=2^{2/3},\qquad c=3\langle q^{2/3}\rangle,\qquad
p=(s-1)c,\qquad r=2\pi\langle q\rangle.
$$

Here $c\simeq2.2432$, $p\simeq1.3176$ and $r\simeq4.0869$. Integrate the short
equation over the two doublings. Their ratio after removing the leading power is

$$
R(25)=1+\frac{pY-rmY^{3/2}}{1+cY-rmY^{3/2}}.
$$

The measured ratio is about **1.00372**. For it to exceed one, the numerator of
the fraction has to be positive. Since $c>p$, this makes the denominator greater
than one. The first duration therefore exceeds the leading duration at the same
counts. Even for equal counts this requires $Y>0.016$. At the other end,
$y(400\ \mathrm{Hz})=4Y$ and stability gives $Y<0.0525$.

- **One leg.** The numerator $pY-rY^{3/2}$ is concave. Its minimum on the closed
  interval is at one of the endpoints. Divide that minimum by the upper bound
  $1+0.0525c$ for the denominator. We get $R(25)>1.0114$.
- **Three or more legs.** To have $R(25)>1$ we would need
  $Y<(p/(3r))^2<0.01155$. That would make the first interval too long.
- **Two legs.** The [short fit](round_trip.md#how-close-does-it-come) gives
  $R(25)\simeq1.00373$.

## What does that identify?

Only a coefficient within a particular approximation. For example, give half the
weight to the picture from $j$ ticks ago and half to the one from $3j$ ticks
ago. The coefficient is linear in $m$, so we get exactly the same leading answer
as a round trip. The next term in the exact sum for a circle is proportional to
$m^2$. In that term the mixture gives five where the round trip gives four. This
difference becomes very small when there are many ticks per orbit.

The result also depends on the work assumption giving the three. Replacing $3y$
by $a y$ would leave us measuring $m/a^{3/2}$.

Even the fitted coefficients can move. Add one more power $q^{4/3}$ to $K$. From
25 to 400 Hz the first recording gives $m\simeq2.15$. Over 20 to 800 Hz we get
about 2.04 with three powers, but the four-power fit gives a **negative** value,
about −0.29. We let all the coefficients vary freely in that check. This last
fit also violates the count bound if we use $B=3AY$ to infer the scale. It
illustrates how the terms can compensate for each other. We cannot read a
literal journey out of the recordings.

## Can another number save the full circular proposal?

No, under the same
[timing assumptions](two_doublings.md#what-did-we-actually-test). Use the full
circular expression from the
[slope calculation](return_calculation.md#what-if-the-counts-are-different) with
$4\pi$ replaced by $2\pi m$. Here are the details for checking the other counts.

**Small scales.** We still need $Y>0.016$. Suppose otherwise. For the relative
duration to rise, the logarithmic slope has to be positive at some $y$ between
$Y/s$ and $sY$. In the notation of the slope calculation, $A(u)\le3u\le3y$, by
concavity. Write $E(y)=2\pi m y^{3/2}$. The slope condition implies

$$
\frac{3E(y)}{2(1+E(y))}<3y,\qquad
E(Y)<\frac{2Y\sqrt s}{1-2sY}<0.043.
$$

Thus the duration factor on the first interval exceeds $0.997/1.043$. The first
duration would exceed 78.5 seconds.

**Two or more legs.** For fixed $Y$, increasing $m$ reduces the time by a
greater fraction at higher frequencies. The largest possible early ratio
therefore occurs for two legs. For two it decreases with $Y$, as proved in the
slope calculation. Even at $Y=0.016$ it is only 1.00286.

**One leg.** If $Y\le0.030$, the early ratio exceeds 1.0063. If $Y$ is larger,
the late ratio is below 0.951. To check this split, write $G(y)$ for the full
one-leg factor and $g=d\log G/d\log y$. Then

$$
g=A(u)-B_1(y),\qquad
B_1(y)=\frac{3\pi y^{3/2}}{1+2\pi y^{3/2}}.
$$

The slope $g$ first increases and then decreases. While $A$ increases it is
concave, and $u(y)$ is increasing and concave. $B_1$ is convex through $y=0.05$,
and still convex at the maximum of $A$, which occurs before $y=0.06$. After that
maximum $A$ decreases and $B_1$ keeps increasing. At $y=0.03$ the slope $g$ is
already decreasing, since $A'(u)<1.72$, $du/dy<1$ and $B_1'(y)>2.29$ there.

It follows that $G(sy)/G(y)$ cannot have an interior minimum. The sign of its
derivative is that of $g(sy)-g(y)$. While the arguments straddle the maximum of
$g$, this difference decreases. For $0.010\le y\le0.030$ the two endpoint ratios
are 1.01004 and 1.00640. The early ratio is a weighted average of ratios in this
range when $Y\le0.030$. For larger $Y$ the entire late comparison lies where $g$
decreases, so the late ratio is at most its value at $Y=0.030$, about 0.94998.

These [numerical checks](../../checks/round_trip.py) constrain predicted
durations. They do not supply statistical bounds on the measured ones. We set
this full circular family aside.

[Back to the idea](round_trip.md) ·
[Signal fits and limitations](predicting_the_signal.md)
