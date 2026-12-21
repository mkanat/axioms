# A good estimate of fall can give the wrong stretch

> **[Traditional physics and experiments](../README.md)** · The reference pull,
> the differential response of nearby probes and the cylinder geometry enter
> this approximation test.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

[Can we decide whether halfway fits?](halfway.md) ·
[Calculations](../checks/cut.md)

Release a probe beside a stationary source. Repeat just a little farther away.
The more distant probe should fall **less** in the first tick if the pull
follows an inverse square.

Try to make the Observer do it with finitely many decisions. Suppose we require
an exact step along the line of centers at every initial separation. Keep just
the pair, the perpendicular clock and their rationally placed records as in
[the halfway test](halfway.md). Give the source a known positive rational
strength $M$ in ruler units.

There is a problem even before we ask for the precise size of the pull.

## Which way will two probes move apart?

Take a separation whose square in ruler units is irrational. The
[two histories](../../axioms/rational_questions.md#keep-two-histories) give a
whole interval of nearby inputs following one finite path. This works for the
path that actually moves the probe, too.

Suppose at the ends of our bracket it moves fractions $a,b$ of the way to the
source. Combine the drawings in perpendicular directions as in the
[one-fraction argument](../../axioms/finite_decisions.md#put-two-drawings-together).
If one direction has weight $1-t$ and the other $t$ in squared distance, the
combined step and the line to the source have components

$$
(a\sqrt{1-t}\,X,b\sqrt t\,Y),\qquad
(\sqrt{1-t}\,X,\sqrt t\,Y).
$$

For the step to be along the line, $a=b$. The same fraction therefore works
throughout that bracket. Require a unique radial result on every allowed history
and it **must** be the same fraction there.

For a positive fraction the more distant probe moves **farther**. Repeating the
release in a nearby arrangement gives the wrong order of the two steps, however
small the interval may be. We didn't assume continuity.

This concerns a universal first step on unrecorded inputs. It doesn't say that
the interval will be large enough for any particular instrument to resolve. We
compared two separate releases. Interpreting them as a pair of simultaneous
probes additionally neglects their influence on one another.

## How well could a finite approximation work?

Here is an example we can calculate. Take a ruler gap as unit. At each whole
number of gaps $n=1,2,\ldots$ we know the value $1/n$. Join successive values by
straight lines **in squared separation**. For $n\le r<n+1$,

$$
Y(r)=\frac1n-\frac{r^2-n^2}{n(n+1)(2n+1)} .
$$

We can choose the interval with finite ruler comparisons. The potential $M Y$
gives the following change of step toward the source at release,

$$
\boxed{\boldsymbol a=
\frac{2M}{n(n+1)(2n+1)}(\boldsymbol x_{\mathrm{source}}-
\boldsymbol x_{\mathrm{probe}}).}
$$

At an exact boundary use the next interval's slope. The fraction is rational.
Its action can be
[specified by finite ties](../../rules/equal_shares.md#what-the-observer-decides)
when the destination is free. One can refine the unit on a measuring ruler
without making it the smallest distance in space.

![The smooth inverse square decreases with distance. Each interval of the finite calculation has a positive slope and ends in a downward jump.](../../figures/radial_chords.svg)

For large $n$ it would be hard to see the difference on a plot of the pull. The
relative error in the **potential** is at most $3/(8n^2)$. Yet the direction of
the relative acceleration **inside each interval** is wrong for a smooth inverse
square. This prevents an exact identification with that formula. The candidate
remains viable on this test if the instrument cannot resolve the discrepancy. We
have to average what the instrument measures.

There is a related finite answer to the [halfway question](halfway.md). The
exact limiting squared speed in that example is $1-2d/(r+d)$, where $d=2M$.
Interpolate $1/(r+d)$ in squared separation in the same way. Now the question
compares two rational affine functions of $r^2$. It always ends. The comparison
differs from the original only in a calculable
[band next to the boundary](../checks/cut.md#how-close-is-the-chord).

## Would the three clouds distinguish the two pulls?

Go back to the
[2015 and 2014 cylinder experiments](../laboratory/atom_experiments.md). Use
uniform cylinders and the
[inferred platform centers](../laboratory/reading_the_cylinders.md) rounded to
35 and 221 millimeters above the middle apex. Apply each pull to each bit of
source material. The vertical average through a cylinder uses only the
difference of the potential at its two ends, divided by the height. This holds
even for the joined lines because their values agree at every join.

Take the ratio of the modeled cylinder signals in the two experiments. The
source strength cancels. The gaps here are **trial spacings** for the
approximation. We have made no identification with the clock gap in meters.

| Trial spacing         | Estimated ratio |
| --------------------- | --------------: |
| 30 mm                 |         1.01064 |
| 10 mm                 |         1.01753 |
| 4 mm                  |         1.01831 |
| 1 mm                  |         1.01845 |
| Smooth inverse square |         1.01846 |

For a spacing of 0.1 mm or smaller, even a
[conservative bound](../checks/cut.md#what-the-cylinders-average) on the
absolute change in the ratio is below $0.000087$. This uses the specified
cylinder model and flight paths. We did not simulate the full apparatus.

The ratio of the two measured **total** phases is $1.00991$. It would be easy to
like the 30 mm row on that basis. But changing the assumed platform heights by a
centimeter can change the ratio by several hundredths. The height reconstruction
itself used a plot computed with a gravity law. And other moving parts
contributed to the measurements. There is no reason here to choose a 30 mm gap.

The experiments can be insensitive to a local failure of the Rule. Conversely, a
disagreement about arbitrarily close ideal probes does not establish a
disagreement with the three clouds. We need both checks.

## Put all three probes in one drawing

There is an important difference between the first example and the experiment.
The three probes **exist at the same time**. A Rule can look at the other two
before deciding how far to move the first.

Try three probes on one side of a source. Put them 80, 81 and 82 sixtieths of a
gap from it. We want each step toward the source to be a little shorter than the
preceding one. We also want the second decrease to be smaller than the first.

Here are the results of one finite Rule. We report the change of step per unit
strength, using just the pull from the one source.

| Distance | If each were alone | All three present | Exact inverse square |
| -------: | -----------------: | ----------------: | -------------------: |
|  $80/60$ |           0.512898 |          0.562487 |             0.562500 |
|  $81/60$ |           0.519309 |          0.548689 |             0.548697 |
|  $82/60$ |           0.525720 |          0.535393 |             0.535396 |

In the first column of results the farthest falls most. In the second, the
decreases are $0.013798$ and $0.013296$. Their difference, calculated before
rounding, is $0.00050153$. The smooth answer is $0.00050191$.

### What decisions did the Observer make?

Measure in the distance a signal travels per tick. We use no smallest length.
Suppose for now that the strengths are given rational numbers in those units.
This is a proposal about **using** a strength.

1. Compare the distances in the experiment. Keep one entry for each distinct
   positive distance. Equal distances get identical answers. We can compare the
   differences
   [directly](../../../../../math/addition_of_differences.md#3-comparing-the-wholes).
2. Bracket each distance between consecutive whole numbers of gaps. Each round
   halves the remaining intervals. Keep an exact tie if we find one. All the
   questions compare lengths built from the present participants. There is no
   promise about rational input.
3. For a distance $r$ in a bracket $[l,u]$ try the fraction $1/u^3$ of the line
   to the source per unit strength. This gives a step of size $r/u^3$. It falls
   short of $1/r^2$ by a fraction at most $1-(l/u)^3$.
4. Before keeping that answer check how much the other distances can magnify its
   error. A nearby second distance makes a difference of two readings small. A
   third can make the difference of those differences smaller still. Use the
   [error test](../checks/cut.md#how-small-an-error-will-do) and keep the first
   fraction that passes for this distance.

With just one probe the test asks that the fractional error be no larger than
the fractional change of $1/r$ on going one signal gap farther. This choice of
accuracy is a proposed Rule. With several probes the same test has to allow for
every subtraction. A tie giving the exact distance can finish at once.

In the example, each probe on its own stops after three halvings, with upper end
$11/8$. Together they take 15, 16 and 15 halvings. Any finite list finishes.
Eventually every two unequal distances are in separate brackets. The
magnifications are then bounded while the possible error keeps shrinking.

### What is guaranteed?

For a single source the Rule gets the order of fall right at every pair of
distances **on the list**. It gets the sign of the second difference right for
three equally spaced probes on the same radial ray. In fact it keeps the signs
of all the
[radial divided differences](../checks/cut.md#what-the-test-protects). For two
probes at arbitrary angles, the error in the difference of the acceleration
vectors is at most $1/(1+r)$ times the size of that difference, where $r$ is the
nearer radius.

An actual cylinder is to the side of the flight paths. Cancellations between
contributions can still matter. Using the
[cylinder calculation](../checks/cut.md#check-the-releases-and-the-return-trip),
if the signal gap were at most a nanometer, the modeled ratio above would change
by less than $0.00000174$ from the smooth value. This is conditional on the
geometry, flight paths and averaging model.

### Write the next positions

Include the distances of **all unordered pairs** in the list. Use $X_i,Y_i$ for
the present and previous positions and $M_i$ for the strengths. Write $f_{ij}$
for the accepted fraction. Use

$$
\boxed{Z_i=2X_i-Y_i+\sum_{j\ne i}M_j f_{ij}(X_j-X_i).}
$$

Each $Z_i$ is a rational sum with coefficients adding to one. We can
[write it with the third Entity](../../rules/the_last_two.md#where-do-x-and-y-come-from)
without erasing the two readings. Neither separate memory nor a new position
supplied as a real number is needed. For distinct bodies whose recorded centers
coincide, give that pair zero contribution by symmetry. Motion through a
physical collision lies outside this approximation.

The same $f_{ij}$ acts in both directions. Weighting by $M_i$, the changes of
momentum cancel exactly, as do their turning effects about any origin. The
[reversal test](../checks/cut.md#check-the-releases-and-the-return-trip) works
since the fractions depend only on the middle arrangement.

**The price is dependence on the other bodies.** A third body can change the
step even apart from its own pull. The old obstruction still holds for separate
experiments. The proposal also uses the present separations everywhere. It is a
finite example for slow motion and nearly stationary sources. Extending it
unchanged to distant, rapidly moving systems would ignore the
[travel of the change](../../topics/propagation.md).

[What if every squared distance is rational?](doubling_the_diagonal.md) ·
[How the measurements were made](../experimental_benchmarks.md) ·
[Verify the calculations](../checks/cut.md)
