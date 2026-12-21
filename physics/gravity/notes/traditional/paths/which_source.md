# Which lead balls pull on the balance?

> **[Traditional physics and experiments](../README.md)** · The competing source
> models are tested through a mechanical balance and quantum alternatives.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

_Research notes, December 21, 2026_

A piece of tungsten stays put while [an atom takes two paths](joining_paths.md).
We keep a record for each path. But the tungsten is also a Collection. What do
we do when the **source** has two alternatives?

Here's one possible Rule. On making the next mark, look at the two positions the
source could occupy. Give the rest of the world the average of the two pulls,
weighted by the chance of each position. Keep doing that, even after someone has
seen and recorded one of the positions.

We can drop that Rule.

## An hour with two lead balls

[Don Page and C. D. Geilker](https://doi.org/10.1103/PhysRevLett.47.979) used
two counters looking at a piece of cobalt-60. The ratio of the counts in thirty
seconds decided which way to run an experiment.

They put two large lead balls next to two smaller balls hanging on a torsion
balance. Call the arrangement that tends to twist the balance clockwise A. Move
both large balls to the opposite sides of their neighbors to get B. The decision
was whether to try A for half an hour and then B, or to do it in the opposite
order. A mirror on the balance reflected a spot of light onto a scale.

The two orders were intended to be about equally likely. Average the pulls of
both orders in every run and we expect little change at the half-hour mark. Even
a persistent bias toward one order would give the **same** bias in every run. It
wouldn't tell the balance which way this particular run went.

![All ten spots move in the direction assigned by the order of the balls. The dashed marks show the calculated shifts.](../../figures/lead_order.svg)

The spot oscillated. The dots show the changes in its fitted equilibrium
position. **Ten choices, ten correct signs.** For A then B the average shift was
$-51.04$ cm. For B then A it was $+52.52$ cm.

Suppose the shifts had nothing to do with the choices and the five labels of
each kind could be reassigned freely among runs. There are 252 ways to do it.
Just one gives as large a correlation in the expected direction. This is a
conditional count with interchangeable labels. The authors used a different
statistical model. The operators knew the decisions and moved the balls by hand.
Neither calculation excludes a disturbance tied to moving the balls.

## Is it the right size?

Treat the small balls as points on a light rod of half-length $L=5$ cm. Each
feels the pull of its neighbor of mass $M=1.497$ kg at $d=4.63$ cm. The other
large ball partly undoes that pull. From the
[inverse square](../../rules/three_marks.md) and the component along the swing
we get

$$
a=GM\left[\frac{1}{d^2}
-\frac{d}{(4L^2+d^2)^{3/2}}\right].
$$

The angular acceleration is $a/L$. For an oscillator with period $T$ the
restoring acceleration per radian is $(2\pi/T)^2$. Use their average period of
710 seconds. The equilibrium twist is about $0.011$ radians to either side. The
mirror doubles the angle. Reversing the arrangement doubles the shift. On a
scale 12.83 meters away this gives **56.6 cm**, compared with **$51.8\pm3.6$
cm** from the ten signed readings (standard error of the mean). We used the
measured $G$. We ignored the rod and mirror inertia, the finite radii in the
moment of inertia, damping and the change of force within the swing. This is a
size check.

## What survives?

The simple average fails because it discards a correlation. A record of which
order occurred and a record of which way the balance turned have to agree in the
**same** history.

A Rule that selects one actual arrangement can do this. So can a Rule that keeps
separate alternatives, each with its own records of both the positions and the
response. The experiment didn't bring the alternatives back together to look for
interference. The paper's argument about a particular semiclassical field
equation depends on its assumptions about measurement.

Try the second Rule. [Can the two Collections share one phase?](one_pair.md)

[Reproduce the ten readings and the calculation](../checks/pair.md)
