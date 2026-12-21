# Could projecting the step explain the reversal?

> **[Traditional physics and experiments](../README.md)** · This tests a
> projection prescription against a model of the frequency evolution of a
> binary.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The [four doublings](four_doublings.md) give us two targets. Compared with the
leading approximation, the signal takes a little **longer** to double early on
and a little **less time** later.

We tried applying the
[two projections](../../rules/gravity_and_the_present.md#how-long-a-step-does-the-rectangle-give-us)
to the amount of sideways motion a pair loses. This can give us **both signs**.
It misses the sizes. One projection fails too, as does every greater whole
number of repetitions of this same projection.

## Which diagonal?

Keep the [inward pull](shape_rule.md#why-three). For a nearly circular orbit,
let $v$ be the length of the last relative sideways step in gaps. Draw a right
triangle with that step as one leg and one gap on the time ruler as the other.

Project the time leg onto the diagonal. Its length is now a fraction $c$ of what
it was. Project it back onto the time leg. The fraction is now $c^2$.

$$
c=\frac{1}{\sqrt{1+v^2}},
\qquad c^2=\frac{1}{1+v^2}.
$$

Use this fraction to decide how much of the leading loss at that separation to
apply. The direction of the step change remains sideways. The count of ticks
stays the same. This proposal concerns the **size** of the loss.

In the notation of [the loss calculation](sideways_loss.md), try

$$
-\frac{\dot L}{L}
=\frac{32\eta}{5\mathcal T}u^4 b,\qquad b=c^m,
\qquad m=0,1,2,\ldots
$$

We are replacing the earlier loss prescription. The reference amount here is the
leading circular loss proportional to $u^4$. Each projection multiplies it by
the same $c$. We proposed this after seeing the measurements. The physical
choice of what to project is a hypothesis.

## Why two projections looked promising

The inward pull gives $v^2=u/(1-3u)$, where $u=M/r$. Using $y=u/(1-3u)^{1/3}$
and $Z=(1-3u)^{-4/3}$ in the
[general formula](sideways_loss.md#two-numbers-for-each-orbit) gives

$$
H_m(u)=\frac{Z-yZ'}{c^m}
=\frac{1-6u}{(1-2u)(1-3u)^{4/3}}
\left(\frac{1-2u}{1-3u}\right)^{m/2}.
$$

For two projections this simplifies considerably,

$$
H_2(u)=\frac{1-6u}{(1-3u)^{7/3}},\qquad
\frac{dH_2}{du}=\frac{1-24u}{(1-3u)^{10/3}}.
$$

The relative time spent near each frequency rises until $u=1/24$, then falls.
**The location of the turn in $u$ is fixed by the Rule.** The counts and rulers
can move it to different frequencies in the recording.

## Can we put the turn in the right place?

Use $u_0$ for $u$ at 50 Hz. As before, adjust the count factor $\eta$ to give
the first doubling its measured duration. The frequency dependence is now fixed
by $u_0$.

| Two projections               |   $u_0$ | Early ratio $R(25)$ | Later ratio $R(100)$ |
| ----------------------------- | ------: | ------------------: | -------------------: |
| Match the early ratio closely | 0.03433 |             1.00372 |              0.92103 |
| Match the later ratio closely | 0.02372 |             1.00558 |              0.98366 |
| From the two fits             |         |             1.00372 |              0.98366 |

Could a value in between do well enough? Here are
[bounds covering the whole range](../../checks/projection_bounds.py). For the
first doubling we allow up to 78 seconds. For comparison, all the early fits in
the [timing table](chirp_calculation.md#getting-the-times-from-the-recordings)
are below 77 seconds.

| Number of projections | Range of $u_0$ | Prediction      |
| --------------------- | -------------- | --------------- |
| None                  | All            | $R(25)\le1$     |
| One                   | All            | $R(25)<1.0013$  |
| Two                   | Up to 0.029    | $R(25)>1.0049$  |
| Two                   | From 0.029 up  | $R(100)<0.9600$ |
| Three or more         | All            | $R(25)>1.0066$  |

The split at 0.029 is a convenient place to divide a calculation. It has no role
in the Rule. Even allowing the early ratio to range from 1.0030 to 1.0045 and
the later one from 0.970 to 0.995, **no row works**. Those ranges are
illustrative tolerances chosen after the fits, wider than the variations in the
[recovery tests](four_doublings.md#could-the-method-be-giving-us-the-reversal)
for the fitted signals. They are not statistical error bounds on the true
motion.

## Can fitting the wrong curve account for the difference?

The bounds apply to the actual time it takes the model to cross each band. We
estimate that time in the recordings by fitting two powers in the phase. The
proposed motion has a different phase. How far off could the fit be?

We
[made signals with the two-projection phase](../checks/GW170817.md#recover-the-ratios-for-two-projections)
and the circular amplitude, with no noise. We then used the same searches as for
the event.

|   $u_0$ | Actual early ratio | Recovered | Actual later ratio | Recovered |
| ------: | -----------------: | --------: | -----------------: | --------: |
| 0.02372 |            1.00558 |   1.00552 |            0.98366 |   0.98654 |
| 0.02900 |            1.00509 |   1.00500 |            0.95950 |   0.96498 |
| 0.03433 |            1.00372 |   1.00359 |            0.92103 |   0.93103 |

The fit can shift the later ratio appreciably. In these examples it still leaves
a discrepancy in at least one band. These three trials do not bound the bias for
every signal. We would set this family aside under the
[assumptions of the timing comparison](two_doublings.md#what-did-we-actually-test).

## How to check all the counts

There are three shortcuts.

**Limit the scale.** We need $0.016<u_0<0.05$. To see the upper limit, note that
$y^3=u^3/(1-3u)$ is proportional to $f^2$. From 50 to 400 Hz it grows by a
factor of 64. Starting at 0.05 or higher would pass the stable limit $u=1/6$
before 400 Hz.

For the lower limit, take $u_0\le0.016$. Throughout the first doubling,
$H_m\ge H_0\ge H_0(0.016)>0.997$, since $c\le1$ and $H_0$ decreases. Also
$\eta\le1/4$ and $y_0=y(u_0)<0.016265$. Thus

$$
D(25)=\frac{5}{96\pi\cdot 50\,\eta\, y_0^{5/2}}
\int_{1/2}^1 q^{-11/3}H_m(u(50q))\,dq > 78\ \mathrm{s}.
$$

**Stop at three.** One more projection multiplies the duration integrand by
$1/c$, an increasing function of frequency. That increases the second interval
by a larger fraction than the first. Hence at any fixed $u_0$, $R(25)$ for
$m\ge3$ is at least its value for three. We bound that value over the entire
scale interval, whether or not every scale is available to each $m$.

**Bound each integral from both sides.** For a doubling starting at $F$, write
$x=(f/F)^{1/3}$. Apart from a common factor and the leading $F^{-8/3}$, the
integral has weight $x^{-9}\,dx$ from 1 to $\sqrt[3]2$. Divide this range and
the range of $u_0$ into small intervals. Throughout each box, the lowest and
highest $u$ are at opposite corners because

$$
\frac{u^3}{1-3u}=\frac{u_0^3}{1-3u_0}\left(\frac{F}{50}\right)^2 x^6.
$$

For $m=1,2,3$ the derivative of $H_m$ has the sign of $m(1-6u)-40u+96u^2$. This
polynomial is strictly decreasing on our branch, so check the endpoints and the
one possible interior maximum. Multiply the resulting bounds by the integrated
weights and add. Divide opposite bounds on successive integrals.

The [script](../../checks/projection_bounds.py) brackets the roots and powers
using integers. It checks the inequalities with fractions before rounding the
printed diagnostics. It runs first with 340 scale intervals and 256 frequency
intervals per doubling, then with twice as many of each.

[Back to the observations](four_doublings.md) ·
[How the earlier two terms failed](two_doublings.md)
