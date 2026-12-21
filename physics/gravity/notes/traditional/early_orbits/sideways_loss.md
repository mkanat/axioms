# Which part of the motion needs to change?

> **[Traditional physics and experiments](../README.md)** · The division of
> orbital loss into changes of motion requires a force prescription and a
> radiation model.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[Two doublings](two_doublings.md) · [Timing calculation](chirp_calculation.md)

Imagine drawing a succession of smaller and smaller circular orbits. For each
one ask two questions.

1. How much area does the line between the two groups sweep out in a tick?
2. How quickly does the pair lose that ability to sweep out area?

The inward pull tells us the first answer at each frequency. The sideways change
tells us the second. Together they tell us how long it takes to get from one
frequency to another.

We found a way to eliminate a whole class of proposals before trying to fit any
of them to the [recordings](two_doublings.md).

## Two numbers for each orbit

Keep the assumptions of [the calculation](chirp_calculation.md#circular-orbits).
Let $u=M/r$, $y=(\pi\mathcal T f)^{2/3}$ and $L=rv$. Leave both the inward pull
and the sideways loss open. Define

$$
Z(y)=\left(\frac{y}{u}\right)^4,\qquad
b(y)=\frac{-\dot L/L}{(32\eta/(5\mathcal T))u^4}.
$$

At frequency $f$ the inverse square alone would give radius $M/y$. Divide the
actual circular radius by this reference radius and raise the ratio to the
fourth power to get $Z$. The quantity $b$ compares the fractional loss of $L$
with the leading loss at the **actual separation**. Both equal one in the
leading approximation.

Why a fourth power? The area swept out is proportional to the square of the
radius at fixed turning rate. Squaring the area gets rid of a square root. Since
$L/M=y^{3/2}/u^2$,

$$
J=\left(\frac{L}{M}\right)^2=\frac{Z}{y},\qquad
\frac{dJ}{dy}=-\frac{Z-yZ'}{y^2}.
$$

The loss Rule gives

$$
\frac{dJ}{dt}=-\frac{64\eta}{5\mathcal T}u^4 bJ
=-\frac{64\eta}{5\mathcal T}y^3 b .
$$

Divide the two derivatives. We get the exact factor multiplying the leading time
in this slowly shrinking circular approximation,

$$
\boxed{\frac{dt}{dy}=\frac{5\mathcal T}{64\eta y^5}H(y),
\qquad H(y)=\frac{Z-yZ'}{b}.}
$$

Changing variables back to $f$ gives the same $H$ in the
[frequency sweep](chirp_calculation.md#the-change-in-frequency). No particular
short-distance law has gone into this calculation.

## A cancellation

Add $a y$ to $Z$, holding $b(y)$ fixed. What happens? $J$ increases by the same
amount $a$ at **every** frequency. The difference in $J$ between any two
frequencies is unchanged. Its loss per second at a given frequency is also
unchanged.

So the entire linear term in $Z$ drops out. For example, suppose near zero we
have smooth expansions $Z=1+a y+O(y^2)$ and $b=1+d y+O(y^2)$. Then

$$
H=1-d y+O(y^2).
$$

There is a qualification. If a proposed loss uses the actual sideways speed,
changing the inward pull can change $b$ as well. The cancellation applies to the
contribution through $Z$ alone.

## A test over a finite interval

We don't have to assume the first correction dominates. Work on a branch where
$Z-yZ'>0$ and $b>0$. Suppose that

- $Z$ is convex over the observed range, so its slope stays constant or grows,
- $b$ stays constant or grows as the frequency increases.

Then $H$ cannot grow. The derivative of its numerator is $-yZ''\le0$, and the
denominator cannot decrease. It follows immediately that the
[ratio of doubling times](chirp_calculation.md#why-equal-counts-give-the-longest-time)
must satisfy $R\le1$. The fit gives **1.00372**. Subject to the assumptions of
that fit, we can set this whole class aside.

There is an even more specific requirement if we keep convexity. $R$ is a
weighted average of $H(2f)/H(f)$, writing $H$ as a function of frequency. Some
$f$ between 25 and 50 Hz must therefore satisfy

$$
\frac{b(2f)}{b(f)}\le\frac{1}{R}\simeq0.9963.
$$

Here we use the central fitted ratio. It says that the **fractional loss
relative to the leading loss at that separation** must fall by at least about
0.37% over some doubling. The total loss can still grow rapidly as the pair
comes closer. The data cannot determine $Z$ and $b$ separately.

## Two choices we can drop

For our [inward step](shape_rule.md#why-three),

$$
Z=(1-3u)^{-4/3},\qquad
\frac{dZ}{dy}=\frac{4}{(1-3u)(1-2u)}.
$$

The slope increases on the stable branch. The
[proposed loss](chirp_calculation.md#the-change-in-frequency) gives
$b=(1+3u/2)/(1-3u)$, which also grows. It fails the test.

A natural second try is to differentiate the squared projections using the
actual circular motion. The proposed step used the inverse-square orbit to
calculate those derivatives. What if we change that instruction?

For a circle of angular rate $\omega$ in radians per tick, the varying part of
the projection table $Q$ oscillates at $2\omega$. Its fifth derivative is
$(2\omega)^4$ times its first derivative. Since $(\dot Q)x=r^2 v$ for a sideways
velocity vector $v$ in tick units, the same reaction formula now gives

$$
b=\left(\frac{\omega^2 r^3}{M}\right)^2=\frac{1}{(1-3u)^2}.
$$

It grows even faster. We can drop this version too.

[Can the strength of the signal tell us what the pair loses?](signal_strength.md)
·
[Lean check of the cancellation, the two-frequency inequality and weighted sums](../../checks/FrequencySweep.lean)
