# What does a falling atom have to remember?

> **[Traditional physics and experiments](../README.md)** · The alternatives
> recombine according to a quantum interference model.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

[The two mirrors](../laboratory/two_neutron_mirrors.md) ·
[The calculation](path_calculation.md) ·
[Another source and another atom](held_atoms.md)

Imagine we can send an atom past a piece of tungsten by either of two paths. One
goes close to the tungsten. The other stays farther away. We bring them back
together and look at the matter interference pattern. Move the tungsten away and
repeat the experiment. How far does the pattern shift?

We might expect to be able to work that out by measuring how much the tungsten
deflects the atom on each path. In one particularly simple proposal we multiply
the separation by the average of the two pulls at each step and add up the
results.

**We can test that proposal with three measurements.** Chris Overstreet and his
colleagues [made all three](https://doi.org/10.1126/science.abl7152).

## How to measure the two pulls

The wide pair of paths was separated by as much as 25 cm. The team also made two
much narrower pairs. They centered one pair on the high path and the other on
the low path. Each narrow pair had a thirteenth of the separation of the wide
pair. On that scale the pull changes little enough that the shift provides a
measure of the local deflection.

Express the shifts as angles. Multiply each narrow reading by thirteen to put it
on the same scale as the wide one. Now subtract the average of those two numbers
from the wide reading. The proposal predicts nearly zero.

![Measured differences at six launch heights and an approximate calculation](../../figures/two_deflections.svg)

When the top path reached 4.3 cm above the center of the ring, the remainder was
**−125 ± 24 milliradians**. At 8.9 cm it was **−182 ± 28**. We get both numbers
from the [released measurements](https://doi.org/10.7910/DVN/O9IS7Y). In our
calculation the small width of the two narrow pairs accounts for less than 3
milliradians at any of the six heights.

## What if each path carries its own record?

In [the proposal for a free step](../present/grouping_a_step.md) we keep track
of the internal changes a system can make while moving from one position to the
next. Try using the accumulated amount to tell us how the two alternatives
interfere when they meet. We have to keep both alternatives until then. The atom
can be a Collection throughout.

Consider holding the two alternatives at different heights for one step. How
much work would it take per unit of inertia to raise something from the lower
position to the upper one? We have to add up the pull **all the way between
them**. The average of the two end readings gives exactly the right answer for a
uniform pull. It even works when the pull increases steadily at a constant rate.
It can be badly wrong near the ring.

This gives a different answer in the experiment. For each step, take that
difference in the cost of reaching the two positions. Add those differences over
the flight. A separate measurement of how much a light pulse kicks the atom
tells us how to convert the sum to a phase. The
[calculation](path_calculation.md) explains why the same conversion occurs in
both measurements. It also explains how a calculation using only the two paths
can give the integral across the gap. We haven't assumed that anything travels
across the gap to measure the pull.

The brown curve is our calculation with approximate paths. It has the right sign
and scale near the ring. **It goes too far.** In particular, one set of narrow
measurements is difficult to explain even with the experimenters' more detailed
calculation. The repeat readings themselves scatter more than expected.
[Here is how much this changes the test](path_calculation.md#what-do-the-repeats-say).
We would drop the simple two-deflection proposal. The precision of the
replacement is still an open question.

## Can we test the record directly?

Insert a third path B midway between the other two, A and C. Make three separate
comparisons with the same paths. For the change on moving the tungsten, call the
measured phase of A relative to B $D(A,B)$, and similarly for the others. If
path B carries the same phase in both experiments, it cancels.

$$
\boxed{D(A,C)-D(A,B)-D(B,C)=0.}
$$

![Three comparisons of the same paths and the predicted cancellation](../../figures/third_path.svg)

We could make this prediction without knowing how many Entities are in the atom,
the size of a tick, the strength of gravity or even the shape of the tungsten. A
common extra influence on B cancels too. An influence on B that changes when we
switch its partner needn't cancel.

The other proposal gives a particularly interesting answer. Let $d$ be the wide
separation at some instant and $F_A,F_B,F_C$ the signed pulls per unit of
inertia. Its contribution to the difference, before the common conversion to
phase, is

$$
\frac d4(F_A-2F_B+F_C).
$$

That's the difference of two differences in pull. It's just what the
[2015 three-cloud experiment](../laboratory/atom_experiments.md) was sensitive
to. This time the spacing changes during the flight. Our estimate of the
discrepancy from zero is about **175 and 220 milliradians** for the two heights
above.

The [2022 experiment](https://par.nsf.gov/servlets/purl/10340035N) used narrow
pairs centered at the two ends. It didn't measure the two halves in this figure.
One could also use thirteen adjoining pairs as narrow as the pairs they did
measure. Each intervening path must then cancel once. Matching the paths, pulse
phases, reference trajectories and source placements between runs would be
essential. The cancellation is a prediction for the common part of the
experiment, with phases compared modulo a full turn.

If **every** such triangle closes, pick any reference path R and define
$I(A)=D(A,R)$. Then $D(A,B)=I(A)-I(B)$. In that sense the experiment could tell
us whether one number per path suffices. Even perfect agreement couldn't tell us
how that number is physically stored.

[What would the Rule be at a single mark?](path_calculation.md) ·
[Data and checks](../checks/atom_paths.md) ·
[Sources](../verification.md#matter-paths-and-tungsten)
