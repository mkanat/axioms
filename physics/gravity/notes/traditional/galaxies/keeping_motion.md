# What has to survive until the next present?

> **[Traditional physics and experiments](../README.md)** · The record must
> support a chosen dynamics for matter with different velocities.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

Suppose we could recover the density, momentum and all six stresses **at every
place**. We could replace all the extra motions at each place by
[at most four](streams.md) that give the same readings. Could we do that at
every present without changing the future?

Here is a test with identical objects. Each has one unit of rest energy. Use one
gap per tick for light. Send sixteen objects to the right at $3/5$ and nine to
the left at $4/5$.

| Group          | Energy | Momentum | Momentum carried across a plane per unit step |
| -------------- | -----: | -------: | --------------------------------------------: |
| 16 going right |     20 |       12 |                                        $36/5$ |
| 9 going left   |     15 |    $-12$ |                                        $48/5$ |
| Total          |     35 |        0 |                                        $84/5$ |

Now turn **every motion** around. All totals stay the same. One tick later, at
$3/5$ of a gap to the right, one arrangement delivers 20 units of energy. The
other delivers zero.

Put a second copy two gaps away, pointing the opposite way to the first, and
reverse both copies in the second experiment. Even a list of how many objects
have each velocity in the **whole** experiment agrees. What matters is which
motion went with which place.

## Could gravity itself remove the ambiguity?

In that example we used
[free steps in a fixed drawing](../present/grouping_a_step.md). Try the same
question in two universes that expand under their own gravity.

Use the [flat homogeneous solution](../cosmology/expansion.md) with a common
$\Lambda$ and common ordinary matter. Take a fixed expanding box. For each group
of extra objects write $v$ for its initial speed and $e$ for its initial total
energy. Distribute the motions equally among the six signed axes, with uniform
density at every place. The flux vanishes and the stresses agree along the three
axes. We can also distribute the directions uniformly over a sphere. We quote
counts per axis and direction.

| Universe | Initial speed | Count | Initial energy | Energy when the scale doubles |
| -------- | ------------: | ----: | -------------: | ----------------------------: |
| A        |         $3/5$ |   448 |            560 |                 $56\sqrt{73}$ |
| A        |       $12/13$ |    65 |            169 |                 $13\sqrt{61}$ |
| B        |             0 |   189 |            189 |                           189 |
| B        |         $4/5$ |   324 |            540 |                $108\sqrt{13}$ |

For each of the six directions we have 513 objects in either universe, with 729
units of energy and $\sum ev^2=1728/5$. Split the resting population equally
among the six lists for counting. Thus the density and pressure agree at the
initial present. The gravitational constraint gives the same initial expansion
rate on the expanding branch. The focusing equation gives the same acceleration.
We can take the same initial gravitational drawing, including its first
derivative.

To get the last column, put $a=1$ initially. The freely moving objects keep
their coordinate momenta in the homogeneous drawing. Their local momenta
therefore fall as $1/a$. The energy of each group in the expanding box becomes

$$
e(a)=e\sqrt{1-v^2+v^2/a^2}.
$$

The physical density also divides by the new volume factor $a^3$. At $a=2$ the
retained fractions of energy are **0.795607 and 0.793415**. This makes the
expansion rates different at the same scale. The count, the initial focusing for
every launch and the initial expansion did not specify the next changes
uniquely.

In fact the two solutions start separating immediately. With $x=a^{-2}$ the
second derivative of the box energy at $x=1$ is $-\sum ev^4/4$, different for
the two lists. The example uses a smooth uniform medium, with integer ratios of
populations. It assumes no lattice of separated point particles whose individual
fields would break homogeneity.

## How far can a fixed memory reach?

A stronger result holds for the free step. Pick any finite number $k$ of past
and current drawings and any highest velocity power $m\ge 0$. At each place
allow access to

$$
\sum e,\quad \sum ev,\quad\ldots,\quad\sum ev^m
$$

on **all** those drawings. There are finite arrangements of identical massive
objects that agree on all these data and on the entire inventory of velocities,
but disagree on the very next distribution of energy. The example above used
$k=1$ and $m=2$.

Here is a construction. It uses one dimension and rational positions and
velocities. Mark the drawings $-(k-1),\ldots,0$. Take $N=k(m+1)+1$ distinct
increasing velocities $v_i$ with rational energy per object. For example choose
increasing rationals $0<t_i<1$ and use

$$
v_i=\frac{2t_i}{1+t_i^2},\qquad E_i=\frac{1+t_i^2}{1-t_i^2}.
$$

Measure positions in small enough common fractions of a gap that each step moves
an integer $d_i$. Represent the energy at position $b$ by the coefficient of
$z^b$ in a finite sum. Moving it $d_i$ positions multiplies that sum by
$z^{d_i}$. Negative powers are allowed.

Form a matrix with $N$ columns. For each observed tick $n$ include $m+1$ rows,
one for each $l=0,\ldots,m$, with entries

$$
v_i^l z^{n d_i}.
$$

Delete column $i$, take the determinant and give it alternating sign. Call the
result $f_i(z)$. The column of all $f_i$ has zero product with every row by
expansion of a determinant with a repeated row. Appending the **next** energy
row $z^{d_i}$ gives a nonzero determinant.

To see why, look at the highest power of $z$ in that determinant. Putting a
larger step against an earlier tick than a smaller step lowers the power. So
each group of simultaneous rows must get its own consecutive set of velocities
in increasing order of ticks. Within each group the signed sum of coefficients
is the determinant of their powers from zero through $m$, a product of nonzero
velocity differences. The final group has just one entry. Thus the leading
coefficient cannot cancel.

Use $(1-z)f_i$ as a signed difference of energy distributions at tick zero. The
factor $1-z$ keeps the next difference nonzero and makes the total difference at
each velocity vanish. Divide by $E_i$ and clear all denominators with one common
multiplier. Put the positive counts in one experiment and the absolute values of
the negative counts in the other. This gives the promised pair.

## What it rules out

A deterministic Rule which keeps only that fixed list of summaries cannot
reproduce all the allowed free motions. This holds even if the Rule sees the
summaries everywhere. It applies to any choice of a fixed finite lookback using
those data.

It leaves open a Rule that follows the individual relationships to the newest
mark, one that restricts the possible distributions, or one with a separate
memory of the motions. There is no contradiction with using a few moments as an
approximation. In a genuinely cold single flow the density and current already
specify the velocity up to the first crossing.

[Exact checks](../checks/streams.md) · [The proposed Rule](same_speed.md)
