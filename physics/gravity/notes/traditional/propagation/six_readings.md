# Which step of a moving source reaches us?

> **[Traditional physics and experiments](../README.md)** · The choice of a
> qualifying step and its weight uses a propagation law and moving-source
> kinematics.

[Gravity](../../../README.md) ·
[Which Change reaches us?](../../topics/propagation.md)

_Research notes, December 21, 2026_

A star moves from $A$ to $B$. By the time the disturbance reaches us the star
may have moved a long way past $B$. Where do we aim the pull?

A tempting answer is to aim at the place the signal came from. With two stars
going around one another that gives an extraordinary result. For the
[Double Pulsar](moving_pull.md) the period would **grow by about three minutes
on each orbit**. The measured period shrinks by about eleven nanoseconds. Drop
that suggestion.

Try separating two questions.

1. **Which part of the source's history can have affected us?**
2. **What would a receiver measure in the presence of that motion?**

The first picks a pair of records. The second uses the whole line they describe.
There is a way to answer both with six readings.

## Pick the records

Use [the distance a change travels](../../rules/three_marks.md) in one tick as a
unit. At the new present $P$ look back at the source's recorded positions. For
each, compare the distance from that position to the receiver at $P$ with the
gap from its mark to the present.

![A signal sent from A at mark zero has passed the receiver. The signal from B at mark one is still on its way.](../../figures/which_step.svg)

In the drawing the star goes three fifths of a gap to the right. It sends a
change from $A$ and then one from $B$. When we make the second mark after $A$,
the first change has reached the receiver. The second hasn't.

We want the last record whose change has arrived and the first whose change
hasn't. The more slowly the source moves compared with the changes, the easier
this is to picture. All we need is that in a tick the source always goes
**less** than one gap. Going back a tick increases the available travel distance
by one and the required distance by less than one. So there is at most one such
crossing.

## Take six readings

A record associates a position with a mark. We can
[read that association from current Entities](../../axioms/finding_the_body.md)
or in some cases
[recover the comparison from just two readings](../../rules/the_last_two.md).
For records $X,Y$ write

$$
[XY]=(\text{gap between their marks})^2-
(\text{separation of their positions})^2.
$$

The two squares are ordinary ruler readings. Each can be obtained by
[questions using the new present](../field/the_whole_step.md). The subtraction
tells us about [available motion](../field/two_squares.md). It does not change
what Similarity means.

Use $A,B$ for the two records we found. Use $P$ for the receiver here and now.
Use $Z$ to describe a **trial** step from $P$. We can keep the proposed spatial
displacement and a copy of a ruler gap now. We haven't made a future mark or
seen where the receiver goes next.

| Pair | Reading |  Example |
| ---- | ------- | -------: |
| $PA$ | $a$     |  $19/25$ |
| $PB$ | $b$     | $-11/25$ |
| $AB$ | $c$     |  $16/25$ |
| $ZA$ | $m$     | $144/25$ |
| $ZB$ | $n$     |  $64/25$ |
| $PZ$ | $s$     |      $1$ |

For the example, try staying at $1.8$ for one more tick. The first two entries
are $2^2-1.8^2$ and $1^2-1.2^2$. Notice $a\ge0$, $b<0$ and $c>0$. The third is
$1^2-0.6^2$.

## What would the source say?

Put the drawing into the
[source's own coasting labels](../field/the_whole_step.md#label-the-trip-with-two-flashes).
The six answers are unchanged. Here $A$ and $B$ are at the same spatial position
with $\sqrt c$ between their dates.

Call the time label of $P$ relative to $A$ in that drawing $t$, and the distance
to the receiver $R$. Then $a=t^2-R^2$ and $b=(t-\sqrt c)^2-R^2$. Subtract to get
$t$. Repeat for the second end of the trial step and subtract the dates. If $u$
is the resulting duration of the trial,

$$
p=\frac{a-b+c}{2}=t\sqrt c,\qquad
q=\frac{m-n-a+b}{2}=u\sqrt c.
$$

We now have **the distance to the line of motion** and **the ordinary squared
length of the trial in that drawing**,

$$
\boxed{R^2=\frac{p^2}{c}-a,\qquad E=\frac{2q^2}{c}-s.}
$$

For the second answer, the spatial part of the trip has squared length $u^2-s$.
Add $u^2$. This is the [whole step](../field/two_squares.md#a-proposed-rule)
that we proposed the source should use.

For a weak source of strength $M$ the new allowance is

$$
\boxed{D(P,Z)=s-2M\,\frac{2q^2/c-s}{\sqrt{p^2/c-a}}.}
$$

For several independent weak sources subtract each one's term, using its own
pair of records. In the example $R=3/4$, $E=17/8$ and $D=1-17M/3$.

Give a few different trial steps. We can recover the
[whole comparison from ten trials](../field/ten_velocities.md#comparing-mechanisms-in-motion)
and calculate what constitutes a repeated step nearby. The source strength $M$
is still an input. None of the six readings tells us how much energy is in an
atom.

## Why the distance to a line?

We just obtained $R$ by changing the labeling of records. There is another way
to get it that explains why an old position by itself fails.

Consider the [spreading response](../../rules/how_the_change_spreads.md). As the
source moves toward us, changes it sends at successive marks arrive closer
together. More contributes in the same receiving interval. As it moves away,
less does. The shift in the arrival rate affects the **size** of the response.

Include that factor in the [calculation of the arriving change](moving_pull.md).
The old distance and the change of arrival interval combine to give exactly the
$R$ above in the coasting case. That is what cancels the large error in the
orbit.

If the source changes direction **after** $B$ we must still use the old line
until that news arrives. We never need to guess where the source really is at
$P$ to get this answer.

## How much gets through during a step?

The two answers can be quite different. Keep the source at the origin from mark
zero to mark one. At mark two the receiver is $2\frac15$ gaps away. Has the
change arrived? **No.** Try a step that takes the receiver another three fifths
of a gap away. The change catches up halfway through the step. The change from
mark one will still be on the way at the end.

How much phase does this source step contribute? In the part that counts, the
distance goes from $2\frac12$ to $2\frac45$. We can use the
[same triangle as for a light pulse](../stars/pulse_shape.md#one-triangle).

$$
\frac{5/2+14/5+3/10}{5/2+14/5-3/10}=\frac{28}{25}.
$$

The logarithm of that ratio adds when we put successive pieces of the trip
together. Divide by the speed $3/5$ and multiply by the whole-step square
$1+(3/5)^2$. We get $(34/15)\log(28/25)$ times $\chi$ and the two energies in
phase units. This is the weak contribution to the receiver. The rest of the
phase can involve other source steps.

The [general calculation](twice_the_track.md#two-moving-steps) uses exactly the
same six readings per pair of steps. We use the two **ends** of each step to
work out the overlap. Halfway is a ratio of distances in the drawing. There is
no new present there. We can even
[decide ties in a two-path experiment](../paths/finite_phases.md#when-the-phase-contains-a-logarithm)
for a class of finite input records.

## What a finite comparison can do

Choosing the pair uses only whole marks. If we use a different pair on the same
straight line, the two boxed readings agree exactly. See the
[algebra in Lean](../../checks/SixReadings.lean). For rational input records the
squares and $E$ are rational. Given a strength recorded in the same units we can
decide the sign of $D$ for one positive source just by comparing signs and
squares. For example, for $s>0$ and $E>0$, compare $s^2R^2$ with $4M^2 E^2$.
Sums involving different radicals can use
[algebraic records](../paths/finite_phases.md#can-several-paths-interfere).

This assumes velocities constant on the selected segments and the incoming
history specified. A source that turns, splits or comes into being needs an
account of the other forces and momentum at that event. An instantaneous change
can put a discontinuity on the front. Taking arrival at equality selects the
later segment there. For a balanced turn we can work out
[how the arrival changes the motion](moving_pull.md#now-let-the-source-turn) by
specifying the response to a sharp switch.

If all we have are the points, [even an exact yes or no](../present/halfway.md)
can fail. An exact answer from a finite numerical record leaves another problem.
The [finite construction restriction](../../axioms/finite_decisions.md) concerns
moving an actual point to the exact new position. Knowing an equation for the
position alone doesn't do that. The
[finite receiver Rule](twice_the_track.md#finish-in-finitely-many-decisions)
gives up exactness. It uses rational multiples of the existing steps and bounds
the error in velocity, displacement and accumulated phase.

[Derive the moving layer at whole marks](../../rules/one_moving_step.md) ·
[When two tracks turn](../field/one_collision.md) ·
[The two stars](moving_pull.md) ·
[Jupiter in front of a quasar](jupiter_motion.md) ·
[Reproduce the checks](../checks/moving_pull.md)
