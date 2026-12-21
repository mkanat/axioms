# How much do the slower turns matter?

> **[Traditional physics and experiments](../README.md)** · The test of earlier
> contributions assumes a connection between the orbital history and the
> waveform.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The [round-trip calculation](return_calculation.md#where-the-circle-enters) uses
a circle turning at today's rate throughout the past. But the pair was turning
more slowly then. Could that explain why the full proposal misses the early
timing?

Under the smoothness conditions below, **the effect is too small**. The first
ratio can reach at most 1.00294. The [fit](four_doublings.md) gives 1.00372. We
are bounding one possible error in the calculation. The other assumptions of the
circular approximation remain in force.

## How much past do we need?

Suppose the Observer has records covering at least the last 1,000 repetitions of
the picture, or 500 orbits. We allow anything before that. We could even have no
earlier records.

We use these assumptions at each present from 25 through 100 Hz.

1. Over those 1,000 repetitions the picture has a smooth, positive, increasing
   angular rate $a$. The function $1/\sqrt a$ is concave in time.
2. At the present, $a\le10^{-6}$ radians per tick. The relative speedup
   satisfies $\epsilon=2\dot a/a^2\le0.001$, with the derivative taken per tick.

These numbers are bounds for a test. None enters the physical Rule. The
concavity holds for a sweep $\dot f$ proportional to $f^{11/3}$. More generally
it holds when $d\log\dot f/d\log f\ge3/2$, as can be checked by differentiating
$f^{-1/2}$ twice.

The picture turns at twice the rate $\omega$ of the line, so $a=2\omega$. In
detector units $\epsilon=(df/dt)/(\pi f^2)$. As a check, take the
[early fitted curve](chirp_calculation.md#getting-the-times-from-the-recordings).
It gives the following estimates, extrapolating below 25 Hz in the first row.

| Frequency now | Frequency 1,000 repetitions ago | $\epsilon$ now |
| ------------: | ------------------------------: | -------------: |
|         25 Hz |                        21.62 Hz |       0.000052 |
|         50 Hz |                        34.37 Hz |       0.000166 |
|         75 Hz |                        41.30 Hz |       0.000325 |
|        100 Hz |                        45.26 Hz |       0.000523 |

We use the curve only to check that the assumptions are reasonable. The bound
below applies to every history satisfying them.

## Compare equal angles

At the present $t$, write $a=a(t)$. Let $\theta(s)$ be how far the picture has
turned since $s$ ticks ago,

$$
\theta(s)=\int_0^s a(t-r)\,dr,\qquad
\theta(T)=X=2\pi\cdot1000.
$$

For a first calculation replace the sum by an integral. The factor in the Rule
is then $4M$ times

$$
I=\int_0^T \frac{1-\cos\theta(s)}{s^2}\,ds.
$$

At constant speed, extending to the infinite past gives $I_0=\pi a/2$, by the
[circle calculation](return_calculation.md#where-the-circle-enters) in the limit
of fine sampling. Write $s(x)$ for the delay needed to accumulate angle $x$.
Integration by parts gives

$$
I=\int_0^X\frac{\sin x}{s(x)}\,dx.
$$

The endpoint term vanishes because we chose a whole number of turns of the
picture. The corresponding weight for today's speed would be $a/x$. We need the
difference

$$
D(x)=\frac{a}{x}-\frac1{s(x)}.
$$

It is nonnegative because the earlier rate was no faster. It also **decreases**.
To see this, take the chord joining the endpoint values of $1/\sqrt{a(t-r)}$
from $r=0$ to $r=s$. Concavity places the curve above its chord. Take inverse
squares and integrate. The average of the inverse square of the chord is the
geometric mean of the two rates. Thus

$$
\frac{\theta(s)}{s}\le\sqrt{a\,a(t-s)},\qquad
D'(x)=-\frac{a}{x^2}+\frac{1}{s(x)^2\,a(t-s(x))}\le0.
$$

The limit at zero is $D(0)=\dot a/(2a)$, from the first two terms of
$\theta(s)=as-\dot a s^2/2+o(s^2)$.

Now pair each positive half of a sine wave with the negative half that follows
it. Because the weight decreases, the integral lies between zero and the
contribution of the very first positive half. In particular

$$
0\le\int_0^X D(x)\sin x\,dx\le2D(0).
$$

The remaining constant-speed integral from $X$ to infinity lies between zero and
$2a/X$ by the same pairing. In the other direction, adding any earlier history
to $I$ contributes at most $2/T\le2a/X$. After division by $I_0$, the relative
error is at most $\epsilon/\pi+4/(\pi X)$ in the integral approximation.

## The sum at individual ticks

The actual [sum](return_calculation.md#a-proposed-comparison-at-the-present)
divided by $4M$ samples $g(s)=(1-\cos\theta(s))/s^2$ at delays $2,4,6,\ldots$
with weight two.

Set $g$ to zero beyond $T$ for the recent part. On $0<s\le\pi/a$ it decreases
from $a^2/2$. This follows from $s\theta'(s)\le\theta(s)$ and
$x\sin x\le2(1-\cos x)$ on $[0,\pi]$. After $\pi/a$, use
$|g'(s)|\le a/s^2+4/s^3$. The total variation is therefore at most

$$
V a^2,\qquad V=\frac12+\frac1\pi+\frac2{\pi^2}.
$$

On each interval of width two the error in using the right endpoint is at most
twice the variation there. Sum and divide by $I_0$. This adds at most $4aV/\pi$
to the relative error. For the older records the discrete tail is bounded by
$1/\lfloor T/2\rfloor\le2/(T-2)$. Combining the bounds gives

$$
\boxed{
\left|\frac{E_n}{4\pi y^{3/2}}-1\right|
\le\frac{\epsilon}{\pi}
+\frac{4}{\pi(X-2a)}
+\frac{4aV}{\pi}
<0.00053.}
$$

Here $4\pi y^{3/2}=4M I_0$. The error is a fraction of the history contribution
alone.

## Could that change the result?

In the full proposal, the duration contains $1/(1+E_n)$. Put $E_0=4\pi y^{3/2}$.
If $\delta$ bounds $0.00053 E_0/(1+E_0)$ in both intervals, the ratio can grow
by at most the factor $(1+\delta)/(1-\delta)$.

As in the [count bound](return_calculation.md#what-if-the-counts-are-different),
$Y=y(50\ \mathrm{Hz})$ must exceed 0.016. Using $1.00053 E_0$ in place of $E_0$
in that lower-duration check still gives over 79 seconds. Stability through 400
Hz gives $Y<0.0525$. We split this range at 0.020. The constant-speed ratio
decreases with $Y$, and $E_0$ is largest at 100 Hz in this comparison.

| Range of $Y$    | Upper ratio at constant speed in the history sum | Upper $\delta$ | Upper corrected ratio |
| --------------- | -----------------------------------------------: | -------------: | --------------------: |
| 0.016 to 0.020  |                                          1.00286 |       0.000036 |               1.00294 |
| 0.020 to 0.0525 |                                          1.00070 |       0.000124 |               1.00095 |

We have allowed the error to act in opposite directions in the two intervals.
Even so, the full proposal falls short. A rapid disturbance, missing records in
the recent interval or a different Rule for comparing earlier turns would
require a new calculation.

[Check the endpoints](../../checks/round_trip.py) ·
[Integrate a changing frequency directly](../checks/returns.md#allow-the-earlier-turns-to-be-slower)
