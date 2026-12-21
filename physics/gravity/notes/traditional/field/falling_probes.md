# What if gravity determines which step is a repeat?

> **[Traditional physics and experiments](../README.md)** · This starts from the
> falling-volume description of general relativity and translates it into the
> language of probes.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

_Research notes, December 20, 2026_

Stand on the floor and let go of a ball. A moment later the separation between
your hand and the ball is growing. Carry out the same experiment while you're
both falling. For a while the ball stays beside your hand.

Suppose we take the second experiment as the simpler one.

> At each new present, let an undisturbed body **repeat its last step as judged
> by freely moving neighbors**.

In [Gravity from Similarity](../../../../gravity_from_similarity.md) we knew how
to repeat a step. Leave a record behind the body and make the body the midpoint
between that record and its next position. Here we have a new question. **What
if the very points we use for that comparison are moving relative to one
another?**

## Seven falling balls

Release a ball. Release six more at the same instant, one on each side of it
along each of three perpendicular rulers. Start them all with the same motion.
Take the three distances across the group.

Far above a spherical Earth the two balls on the vertical line start moving
apart. The lower one falls faster. The ends of each horizontal line start coming
together. The Earth pulls them in slightly different directions.

By how much? Suppose each diameter is $d$, the distance to the center of the
Earth is $r$ and the acceleration there has magnitude $a$. For an inverse square
and $d$ small compared with $r$, the initial changes of step across the group,
per unit of time squared, are

| Diameter    | Relative acceleration |
| ----------- | --------------------: |
| Vertical    |               $2ad/r$ |
| East–west   |               $-ad/r$ |
| North–south |               $-ad/r$ |

The vertical result follows by differentiating the inverse square. Horizontally,
the directions of fall differ by the angle $d/r$.

**The three fractional accelerations add up to zero.** The group changes shape
in empty space while its volume initially has zero second derivative. We could
measure a considerable pull and still get that answer.

Now imagine the same experiment just inside a uniform, transparent sphere of
material that the balls can pass through. There the pull increases in proportion
to the distance from the center. All three diameters start shrinking. This
distinction between changing shape and losing volume gives us a different
starting point for a Rule.

## What shall we ask the Observer to do?

1. Create the next mark on the
   [time ruler](../../rules/gravity_and_the_present.md). Use the
   [records](../../../../gravity_from_similarity.md#91-how-to-keep-a-position)
   of the last arrangement and the present relationships to work out the new
   steps together.
2. Give every neighborhood a common way of comparing steps. An atom can use part
   of a step to change its internal arrangement. Light takes the limiting step.
   A freely moving body carries its motion on from one comparison to the next.
3. Require that a tiny group released as above begin losing volume at a rate
   determined by the energy and the pressures **right there**. Require this also
   when we launch the whole group past the material. Matter in the neighborhood
   can then be moving relative to the balls.

The third idea comes from
[Baez and Bunn's account of Einstein's equation](https://arxiv.org/abs/gr-qc/0103044).
In particular, a group falling through empty space can have its shape changed by
distant matter. A wave passing through can do that too. We need the earlier
arrangement and the motion of the surroundings to know which shape change we'll
get.

These are **physical proposals**. The axioms let us make and keep comparisons.
They do not say that every physical mechanism must use the same comparison.

## One step, three experiments

Here is a case where we can write the comparison particularly simply. Measure
distance in gaps on the time ruler. Take one gap per tick to be the speed of
light far from the source. There is no shortest distance.

Outside a single stationary spherical body, imagine marking the motion of balls
that fell radially from rest very far away. At radius $r$ their inward speed is
$u$. Let $v$ be another body's step per tick in the drawing, positive outward.
For radial motion the proposed comparison is

$$
\boxed{\text{fraction of the usual internal rate}
=\sqrt{1-(v+u)^2}},\qquad u^2=\frac{2M}{r}.
$$

$M$ is the strength of the source, expressed as a length in gaps. The
[calculation](ten_velocities.md) gives the general Rule and explains how $M$
enters. These particular positions and readings use a choice of records called
[Gullstrand–Painlevé coordinates](https://arxiv.org/abs/gr-qc/0411060).

**Let a ball go along with the others.** Its step is $v=-u$. As it moves inward
its next step is longer. Differentiate the step along its path,

$$
\frac{dv}{dn}=v\frac{dv}{dr}=\frac12\frac{d(u^2)}{dr}=-\frac{M}{r^2}.
$$

Here $n$ counts presents. This is how an inverse square can arise from a Rule
for repeating motion. We still have to explain the size of $M$.

**Hold an atom up.** Its step is $v=0$. Its internal rate compared with the same
mechanism held far away is $\sqrt{1-2M/r}$. At a greater height it completes
more of its cycle per tick. Every mechanism in this example gets the same
sequence of presents. Nothing changes the spacing of the marks on the time
ruler.

**Send a flash each way.** At the limiting step the square root vanishes. The
outgoing step is $1-u$ and the incoming one is $-1-u$. Between two fixed radii
the number of ticks for a return trip is

$$
\int_{r_1}^{r_2}\left(\frac{1}{1-u}+\frac{1}{1+u}\right)dr
=\int_{r_1}^{r_2}\frac{2\,dr}{1-2M/r}.
$$

This takes longer than twice the coordinate separation. A clock at the sender
counts cycles during those ticks according to the very same square root. A local
pair of freely falling experimenters still measures light moving one unit each
way. The individual coordinate speeds above depend on the choice of records.

Measure how a ball falls. That fixes $M$ for this source. The clock comparison
and the light trip then have **no further strength to choose**.

## What have we got?

We can make all three calculations, rotation and waves part of one system. In
the smooth limit the particular Rules below give **general relativity**, with
the measuring apparatus described as physical systems changing at successive
presents. This explains why the familiar successful calculations are available.
Agreement inherited this way gives no evidence for a preferred present over
other descriptions of the same observations.

There are two important prices.

- We have to give the neighboring comparisons dynamics of their own. A sum of
  inward steps toward the current positions of distant companions won't do it.
- We need a measure of a Collection's total energy, including its internal
  motions and binding. The [count of its members](../../rules/inertia.md) alone
  doesn't provide that measure.

This gives us a candidate for **how** gravity acts. Whether the axioms admit an
exact finite Rule with those predictions, and whether it predicts the absolute
strength with no calibration, are separate questions.

[The ten comparisons and the equation](ten_velocities.md) ·
[What sets the strength?](../strength/source_strength.md) ·
[Experiments with clocks and light](../stars/solar_and_laboratory.md) ·
[Testing both effects in the Double Pulsar](../stars/pulse_and_light.md)
