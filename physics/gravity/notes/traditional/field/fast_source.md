# How much does a moving body contribute?

> **[Traditional physics and experiments](../README.md)** · The predicted signal
> depends on the assumed energy and motion of the source.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[Empty space at every mark](empty_at_every_mark.md) ·
[Four tracks with unknown strengths](one_collision.md)

We've obtained two balances at a meeting of straight tracks. The weights $e$
must add to the same amount coming in and going out. So must $e\boldsymbol v$.
Suppose we don't know what number $e$ to put on a moving body. How much can the
balances tell us?

## Start one at rest

Use two identical bodies. In one drawing they approach one another at speed $b$
and leave at the same speed on a perpendicular line. Assume such turns can occur
with the bodies' internal states unchanged and no other appreciable outgoing
contributions.

Look at this same encounter in the
[echo labels](the_whole_step.md#label-the-trip-with-two-flashes) of one
approaching body. Its partner is coming at speed

$$
w=\frac{2b}{1+b^2}.
$$

After the turn both bodies have forward speed $b$ and opposite sideways speeds
$b\sqrt{1-b^2}$. Those relations use only the transformation of the _tracks_. We
haven't said how the weights transform.

Require the
[empty-space test](empty_at_every_mark.md#could-a-bad-join-go-unnoticed) in this
drawing. Call the weight at rest $M$, the weight at speed $w$ $e$ and the
**total** on the two departing tracks $f$. Then

$$
e+M=f,\qquad we=bf.
$$

Eliminate $f$. For $0<b<1$ we get

$$
\boxed{\frac e M=\frac b{w-b}=\frac{1+b^2}{1-b^2}
=\frac1{\sqrt{1-w^2}}.}
$$

For example, take $b=1/2$. The other body comes in at four fifths of the signal
speed and must contribute five thirds as much as a body at rest.

To get this law for all speeds of one kind of matter, we have to allow the
corresponding family of turns or have some other way to relate the weights. For
a single turn the result applies at that one speed. The earlier
[coasting calculation](what_the_tracks_require.md#evaluate-one-end) got the same
factor from transforming the entire step comparison. Here we only transformed
the positions and dates of the collisions and tracks.

## Look at the photographs

[Champion](https://doi.org/10.1098/rspa.1932.0108) photographed pairs of
electrons coming out of collisions in a cloud chamber. The two arms of a fork
are especially useful. One electron starts approximately at rest, the other is
moving fast. How far apart should the two arms go?

For an elastic collision of equal bodies, measure the angles $\theta,\phi$ on
opposite sides of the incoming direction. The two balances with the weight above
require

$$
\tan\theta\tan\phi=\frac{2}{1+1/\sqrt{1-w^2}} .
$$

See the [derivation and data](../checks/track.md#the-photographs). At low speed
the opening is close to a right angle. At high speed it narrows. Use each
reported incoming speed and one arm angle to predict the total opening.

![Angles predicted from one arm and the incoming speed compared with fifteen observed openings. The observed angles are all below ninety degrees.](../../figures/forks.svg)

For the nearly symmetric eleventh fork the rounded speed is $0.91$, the arm
angle $36.9^\circ$. We predict $74.9^\circ$. The measured opening is
$75.2\pm0.5^\circ$. For the 14 selected forks the root mean squared error is
$0.89^\circ$, compared with $10.06^\circ$ for a right angle.

The fifteenth fork departs from the collision plane by $9.7^\circ$. The two-body
calculation misses its opening by $3.75^\circ$. Including it raises the overall
error to $1.29^\circ$. The prediction bars show central values. The vertical
error bars describe only the observed opening. One of its arms also enters the
prediction, and the incoming speeds were inferred from magnetic curvature using
a momentum law. These are useful consistency checks with shared inputs.

## Use heat to check the speed law

[Bertozzi](https://doi.org/10.1119/1.1970770) timed electrons along an 8.4-meter
flight path. He also stopped them in an aluminum disk and measured how much heat
they deposited. At two accelerator settings the same amount of charge gave
deflections of 12.5 and 36.5 divisions on the calorimeter readout. The second
beam delivered $2.92$ times as much heat per electron.

Assume this heat measures kinetic energy, proportional to the extra weight $e-M$
in the balance. The first speed was $0.960$ of the speed of light. With
$g(v)=1/\sqrt{1-v^2}$, the second final speed must satisfy

$$
g(v_2)-1=2.92\,[g(0.960)-1].
$$

This gives $v_2=0.9931$. Some acceleration took place in roughly the first meter
on the second run. Let that meter be traveled anywhere between the initial and
final speeds. We predict **28.20 to 28.31 nanoseconds**. The reported average
speed gives **28.37 nanoseconds** with the paper's rounded light speed. The
stated scale of the absolute timing error was under 0.7 nanoseconds. The range
of the prediction describes only where acceleration occurred. It doesn't include
the uncertainties in the two heat readings and the first timing.

For comparison, energy proportional to speed squared throughout would require a
final speed $1.64$ times the speed of light and at most 18.51 nanoseconds.
Neither calculation needed the electron mass or the absolute calorimeter
calibration.

## What about the pull itself?

Neither electron experiment weighed the gravitational field of a beam. A
[proposal for the Large Hadron Collider](https://arxiv.org/abs/2504.10942)
describes a much more direct test.

Put a small detector beside a nearly straight beam. Let $r$ be the distance to
its axis and $v$ the bunch speed in signal units. Restore the time and mixed
entries using [the whole trial](the_whole_step.md). For a compact bunch passing
at $t=0$,

$$
h_{00}=\frac{2e(1+v^2)}{\sqrt{v^2t^2+(1-v^2)r^2}},
\qquad h_{0r}=0 .
$$

A stationary detector gets a transverse acceleration
$\tfrac12\partial_r h_{00}$. Integrate through the passage, neglecting detector
motion during it. The change of velocity in signal units is

$$
\boxed{\Delta v_r=-\frac{2e(1+v^2)}{vr}.}
$$

For equal energy per passing bunch and equal rates of passage the predicted
ratio between two beams depends only on $(1+v^2)/v$ and inverse distance. The
integrated impulse is unchanged if we spread the bunch out along its line while
keeping its speed and total energy fixed.

For an absolute estimate switch to SI units, writing $c$ for the speed of light.
Use the **measured** conversion $e=GE/c^4$ for energy $E$. With energy per
second $P$ passing the detector the mean inward acceleration becomes

$$
\frac{2GP}{c^3r}\frac{1+v^2}{v}
\longrightarrow \frac{4GP}{c^3r}
\quad\text{as }v\to1.
$$

At $3.8\times10^{12}$ watts and one millimeter we obtain $3.77\times10^{-20}$
meters per second squared, agreeing with the proposal's estimate. This is a
calculated target. A detection would test the source assignment in a regime
quite different from a [floating cylinder](floating_source.md). The numerical
estimate still needs [one absolute calibration](../strength/source_strength.md).

[Checks](../checks/track.md) · [Sources](../verification.md#one-moving-step)
