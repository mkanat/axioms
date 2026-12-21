# How far does one Change go in three ticks?

> **[Proposed Rules](README.md)** · A midpoint update, addition of disturbances,
> symmetry and scaling in three dimensions enter before the distance law.

[Gravity](../../README.md) ·
[Which Change reaches us?](../topics/propagation.md)

_Research notes, December 21, 2026_

Light a lamp at one end of a room. The other end lights up a little later. Turn
it off and the other end goes dark a little later too.

Suppose there is something about a piece of matter that affects its
surroundings. How would the surroundings find out?

We tried [telling the Observer how much to pull](gravity_and_the_present.md).
Here we'll try telling it **how to carry a change forward**. We won't give it a
formula for how the pull varies with distance.

## Start with a hand and a record

Let a hand move one place along a ruler on every tick. Keep a record of where it
was a tick ago. How do we make the hand repeat its step? Put it where **its
present position is the midpoint of the old and new positions**.

Give the other places in the room hands of their own. They could record
something that affects how a body moves. Allow what the hands say **now** to
change the midpoint for each hand. Keep the rest of the construction.

> At the new present, take the previous reading and reflect it through the
> midpoint supplied by the current readings.

The [space paper](../../../../space/space_from_reason_alone.md) gives us
midpoints and a way to do the reflection. The
[time paper](../../../../time/relational_foundations_of_observable_time.md) lets
one Change trigger another and supplies the marks for keeping records. Giving
the surroundings a say in the midpoint is a **proposed physical Rule**.

Here are the other guesses for a weak disturbance in otherwise uniform
surroundings.

- Two small disturbances add. Moving the whole experiment moves the answer with
  it. If every hand agrees, each just repeats its step.
- Give the hands a change of step at one place. Its contributions elsewhere all
  have the same sign. There is some spread, with no favored direction in the
  mean or in the mean square.
- Look after one, two and three ticks. Stretch the first drawing to twice and
  three times its size. The **shares** of the response in corresponding regions
  agree.

This last guess does real work. It says that the spreading itself introduces no
additional distance over these intervals. It allows a change to reach many
different distances in a tick. In particular we haven't said to put anything on
a sphere.

## Compare two ways of getting there

Start every hand at zero. Give one a change of step. Call the patterns we read
after one, two and three ticks $K_1,K_2,K_3$.

Use one pattern as instructions for where to start copies of another. For
instance $K_2 K_2$ means take the readings after two ticks, start a new
experiment with those amounts as changes of step, and read two ticks later. It
matters that we start again. Simply letting the first experiment continue gives
$K_4$.

The midpoint Rule forces a particular answer.

$$
\boxed{K_2 K_2 = K_3 K_1 + K_1 K_1.}
$$

To see it, call twice the midpoint supplied by the current readings $A$ acting
on those readings. Starting from zero gives $K_2=A K_1$. On the following tick
we have to subtract the old reading $K_1$, so $K_3+K_1=A K_2$. Apply this to a
copy of $K_1$. We can interchange the order of copies because each contribution
lands at the sum of the two displacements. This gives the boxed equation.

The total readings are 1, 2 and 3 in units of the first change. So the totals in
the box agree automatically, $4=3+1$. **The readings have to agree at each place
too.**

## Where could the change have gone?

Use the first pattern as weights. Take the mean squared distance the change
traveled. Call this $s$. Now measure how much the squared distances differ from
their mean.

For $d$ independent spatial directions the
[calculation](how_the_change_spreads.md) gives

$$
\boxed{\operatorname{mean}\big[(r^2-s)^2\big]
=\frac{2(3-d)}{5d}s^2.}
$$

In four dimensions the right side would be negative. In **three** it's zero.
Every contribution must have gone just as far. The full comparison also forces
equal shares in equal solid angles.

This is a restriction on the directions in which this kind of change can spread.
The space paper allows more dimensions. The calculation also allows one or two.
It doesn't explain by itself why we see three.

## Keep the source there

A single change of step is one experiment. Now start from rest and keep adding
the same input on each tick. The total response after $n$ ticks grows as $n^2$.
Make the same stretching assumption for this second experiment.

There is only one way to distribute that response in three dimensions.

1. Take two independently directed copies of the first experiment's step, each
   of the length reached after $n$ ticks.
2. Take the **midpoint** of their ends.

Here we are describing shares. There is no random choice in the Rule. Each pair
contributes its share. Halving a distance on the drawing uses no additional mark
on the time ruler.

![At the third mark the single change is on the sphere of radius three. A steady source fills it, with a quarter of the response in each of four layers.](../figures/three_marks.svg)

_The drawing cuts through the middle of a three-dimensional ball. A layer
includes the whole way around it. The unit of distance here is how far a single
change travels in one tick._

Hold the first direction fixed. The projection of the second along it is spread
evenly between $-n$ and $n$. Equal-height belts on a sphere have equal areas. By
the midpoint identity, if the projection is $z$, the squared distance of the
midpoint from the source is

$$
r^2=\frac{n^2+nz}{2}.
$$

So **equal intervals of squared distance receive equal shares**. The fraction
inside radius $r$ is $r^2/n^2$ for $r<n$. Multiply by the total, proportional to
$n^2$. The amount inside that radius stays the same on every subsequent tick.

Double the radius and the amount inside goes up by four. The volume goes up by
eight. The same argument applies to a layer with both its radii doubled. The
response per unit volume is halved.

$$
\boxed{Y(r)=\frac{B}{r}}\qquad\text{behind the advancing front.}
$$

## What would make a body fall?

Here is one more proposed Rule. Change the body's step in the direction of
increasing $Y$, by the slope of $Y$.

For a stationary source we can read this slope exactly with two comparisons.
Take the reading halfway to the source and the one twice as far away, both after
the front has passed.

$$
\boxed{
\frac{Y(r/2)-Y(2r)}{2r-r/2}
=\frac{2B/r-B/(2r)}{3r/2}=\frac{B}{r^2}.
}
$$

Any two different radii with product $r^2$ give the same slope. We don't have to
choose a tiny distance over which to measure it. The
[five gaps between pieces of silicon](../traditional/laboratory/five_gaps.md)
test the distance dependence with the overall strength removed.

## What have we learned about gravity?

We got the inverse square without putting a power of the distance into a pull
Rule or assuming [Einstein's equation](../traditional/field/ten_velocities.md).
We did put in a definite way of keeping records, a scaling hypothesis and a Rule
for how a probe responds. The familiar wave equation describes the same
propagation in the smooth case. The
[derivation and checks](how_the_change_spreads.md) say exactly where that
connection appears.

Three questions still matter.

- **How much does each source contribute?** The argument leaves $B$ free.
  [One unit per Entity per Planck tick](carrying_a_change.md#one-unit-per-entity)
  fails by more than fifteen orders of magnitude for gold.
- **What is changing?** If a passing wave simply expanded both transverse
  directions alike, it would fail our
  [three-receiver test](../traditional/waves/three_receivers.md). The
  propagation Rule could carry several different changes. It doesn't choose
  them.
  [Which distance does a source change?](../traditional/field/two_squares.md)
  tries one answer.
- **Can the Observer do it?** No fixed finite list of directions works exactly
  on every input. There are [finite constructions](carrying_a_change.md) for
  particular records, including an exact calculation at whole marks for
  stationary sources.

[The mathematics](how_the_change_spreads.md) ·
[What the Observer can calculate](carrying_a_change.md) ·
[Proof and numerical checks](checks/three_marks.md)
