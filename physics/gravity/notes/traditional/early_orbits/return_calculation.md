# Adding the differences from earlier turns

> **[Traditional physics and experiments](../README.md)** · The sum over past
> turns is defined by a model of delayed orbital losses.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[The idea](round_trip.md) · [What the signal tells us](predicting_the_signal.md)

## A picture made from squared projections

Let $e$ be the unit vector along the line between the groups. In two
perpendicular directions in the orbital plane its components are $e_1,e_2$.
Write down

$$
P=(e_1^2-e_2^2,\ 2e_1e_2).
$$

We can obtain the second component by subtracting the squared projections on the
two diagonals of the same axes. Pythagoras gives $|P|^2=(e_1^2+e_2^2)^2=1$. The
same $P$ represents the line pointing either way. If the line makes angle
$\phi$, then $P=(\cos 2\phi,\sin 2\phi)$.

For any two pictures,

$$
|P-P'|^2=4\left(1-(e\cdot e')^2\right).
$$

So we can do the comparison using only lengths and projections. We need neither
an absolute direction nor a way to compute angles at each tick.

## A proposed comparison at the present

Let $n$ be the number of the new present. As in the
[recorded positions](../early_rules/recorded_positions.md), suppose that the old
positions can still be recovered from Collections. Take the history of the pair
back as far as those records exist. Measure lengths in gaps $h$ and put
$M=(N_A+N_B)U/h$.

For each positive integer $j$ for which the pair is recorded $2j$ ticks ago,
include one comparison in the following sum,

$$
\boxed{E_n = M\sum_j \frac{|P_n-P_{n-2j}|^2}{j^2}.}
$$

The proposal uses one gap per tick for each leg of the comparison. An outward
trip of $j$ gaps and a return take $2j$ ticks. We use the same numerical weight
$M/j^2$ as the inverse-square pull at that distance. This assigns a weight to an
earlier record. We need no actual object at that location and no smallest
separation of material Entities.

$E_n$ is dimensionless in the chosen units. It vanishes if the line has never
changed direction. Comparing twice as many old records does not double the
effect. Once we have included all available terms through $j=J$, the sum of any
more is at most $4M/J$, by comparison with the integral of $4M/x^2$. A finite
history gives a finite sum.

## Where the circle enters

First consider a pair long established on a circular orbit with a constant angle
$\omega$ per tick. During the round trip the line turns by $2j\omega$, so the
picture turns by $4j\omega$. For the limiting sum over a long history,

$$
E=M\sum_{j=1}^\infty\frac{2-2\cos(4j\omega)}{j^2}
=M(4\pi\omega-8\omega^2),\qquad 0\le 4\omega\le 2\pi.
$$

Here is one way to get the sum. Take an arc of length $x$ on a unit circle. Mark
the arc with a one and the rest with a zero. The mean is $p=x/(2\pi)$. The mean
square difference from that mean is $p(1-p)$. Resolve the same difference along
the perpendicular Fourier modes. At each nonzero integer $j$ the coefficient is
$(1-e^{-ijx})/(2\pi i j)$. Pythagoras for the modes (Parseval's identity) gives

$$
p(1-p)=\frac{2}{4\pi^2}\sum_{j=1}^\infty
\frac{2-2\cos(jx)}{j^2}.
$$

Multiply by $2\pi^2$ and set $x=4\omega$.

For the signal $f=\omega/(\pi\tau)$, write $\mathcal T=M\tau$ and
$y=(\pi\mathcal T f)^{2/3}$. Then $M\omega=y^{3/2}$. The term $8M\omega^2$ is a
fraction $2\omega/\pi$ of the first term. In the limit of many ticks per turn we
have

$$ E\simeq 4\pi y^{3/2}. $$

Using this result for a shrinking orbit is another approximation. We treat the
motion over the relevant earlier turns as circular with today's frequency. The
tail bound controls distant records. It does not bound the change in frequency
during recent turns. The following test concerns this circular approximation. We
[bounded the effect of slower earlier turns separately](earlier_turns.md).

## How the work enters

Keep the [inward step](shape_rule.md#why-three) and the notation of
[the loss calculation](sideways_loss.md#two-numbers-for-each-orbit). In
particular

$$
u=\frac{M}{r},\quad v^2=\frac{u}{1-3u},\quad
L=rv,\quad y=\frac{u}{(1-3u)^{1/3}},\quad
\eta=\frac{N_A N_B}{(N_A+N_B)^2}.
$$

The leading fractional loss of $L$ per tick at separation $r$ is
$k=32\eta u^4/(5M)$. With just the inverse-square pull, the squared circular
speed would be $u$. The tangential decrement would then be $k\sqrt u$, doing
work of magnitude $ku$ per unit of reduced inertia to first order in that
decrement.

Try using the same work, increased by the fraction $E_n$. At the actual speed
$v$, take the amount $ku(1+E_n)/v$ out of the sideways step. This prescription
is for a nearly circular pair with nonzero $v$. It only specifies tangential
work. Proving an energy balance for the entire velocity-dependent inward Rule
would require more.

The fractional loss of $L$ is now $kb$ per tick with

$$ b=\frac{u}{v^2}(1+E_n)=(1-3u)(1+E_n). $$

Use the circular value of $E$ in the [balance equation](sideways_loss.md). The
multiplier of the leading time becomes

$$
\begin{aligned}
H_{\mathrm{full}}
&=\frac{1-6u}{(1-2u)(1-3u)^{7/3}(1+4\pi y^{3/2})}\\
&=1+3y-4\pi y^{3/2}-4y^2+O(y^{5/2}).
\end{aligned}
$$

Here $u=y-y^2+O(y^3)$. The short approximation stops before the $y^2$ term. It
has derivative $3-6\pi\sqrt y$, giving the
[turn in the timing](round_trip.md#what-the-equation-says). Both expressions
preserve the leading loss at large separations.

## What if the counts are different?

For the full circular proposal **equal counts give the largest value of each
timing ratio** once we have matched the time from 25 to 50 Hz. The argument is
similar to the
[earlier test](chirp_calculation.md#why-equal-counts-give-the-longest-time).
Here $H$ rises before it falls, so we need to check the slopes.

Write $Y=y(50\ \mathrm{Hz})$. We need $Y>0.016$. Otherwise throughout the first
doubling $u\le0.016$ and the numerator $Z-yZ'$ of the balance equation exceeds
$0.997$, by the
[projection calculation](projection_test.md#how-to-check-all-the-counts). We
also have $b\le 1+4\pi(0.016)^{3/2}$. Even with $\eta=1/4$ the first duration
then exceeds 79 seconds. As a result, from 25 Hz up to the stable limit $u=1/6$
we need only $0.010<y<0.21$.

Differentiating the full expression gives

$$
\frac{d\log H_{\mathrm{full}}}{d\log y}=A(u)-B(y),
\qquad
A(u)=\frac{u(3-44u+84u^2)}{(1-2u)^2(1-6u)},\quad
B(y)=\frac{6\pi y^{3/2}}{1+4\pi y^{3/2}}.
$$

This slope decreases throughout the required interval. To verify it use

$$
A'(u)=-\frac{9}{2(1-6u)^2}+\frac{19}{2(1-2u)^2}
-\frac{2}{(1-2u)^3},\qquad
B'(y)=\frac{9\pi\sqrt y}{(1+4\pi y^{3/2})^2}.
$$

$A'$ decreases, since on differentiating again the first negative term alone
exceeds the positive term in magnitude. Also $0<du/dy<1$. The only interior
extremum of $B'$ is a maximum. This gives the following endpoint bounds.

| Range of $y$   | Lower bound on $u$ | Upper bound on $dA/dy$ | Lower bound on $B'$ |
| -------------- | -----------------: | ---------------------: | ------------------: |
| 0.010 to 0.020 |             0.0098 |                   2.69 |                2.75 |
| 0.020 to 0.210 |             0.0190 |                   2.29 |                2.65 |

At fixed $\eta$, the first duration decreases with $Y$ because its integrand is
proportional to $Y^{-5/2} H_{\mathrm{full}}(Yq^{2/3})$ at
$q=f/(50\ \mathrm{Hz})$, and the slope above stays below $5/2$. Decreasing
$\eta$ therefore requires increasing $Y$ to restore the duration. A larger $Y$
increases the time by a smaller fraction, or decreases it by a larger fraction,
at every higher frequency. The ratio of two successive durations decreases.

The [numerical check](../../checks/round_trip.py) matches the first duration to
76.9640929 seconds. Equal counts give $Y\simeq0.01654591$. The three ratios are
about 1.002613, 0.995523 and 0.975230. The
[comparison table](round_trip.md#how-close-does-it-come) rounds the upper limits
upward. These are bounds on the circular prediction with that first duration
held fixed. The recorded durations are estimates.

[Run the calculation](../verification.md#comparing-earlier-turns) ·
[Test the phase in the recordings](predicting_the_signal.md)
