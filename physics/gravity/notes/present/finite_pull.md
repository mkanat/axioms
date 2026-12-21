# A good estimate of fall can give the wrong stretch

[Gravity](../../README.md) · [The present and finite Changes](README.md)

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
[two histories](rational_questions.md#keep-two-histories) give a whole interval
of nearby inputs following one finite path. This works for the path that
actually moves the probe, too.

Suppose at the ends of our bracket it moves fractions $a,b$ of the way to the
source. Combine the drawings in perpendicular directions as in the
[one-fraction argument](finite_decisions.md#put-two-drawings-together). If one
direction has weight $1-t$ and the other $t$ in squared distance, the combined
step and the line to the source have components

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
[specified by finite ties](../early_rules/equal_shares.md#what-the-observer-decides)
when the destination is free. One can refine the unit on a measuring ruler
without making it the smallest distance in space.

![The smooth inverse square decreases with distance. Each interval of the finite calculation has a positive slope and ends in a downward jump.](../figures/radial_chords.svg)

For large $n$ it would be hard to see the difference on a plot of the pull. The
relative error in the **potential** is at most $3/(8n^2)$. Yet the direction of
the relative acceleration **inside each interval** is wrong. We discard this as
an exact local Rule for empty space. It is useful as a way to estimate what an
experiment would see if it averaged over intervals.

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

[What if every squared distance is rational?](doubling_the_diagonal.md) ·
[How the measurements were made](../experimental_benchmarks.md) ·
[Verify the calculations](../checks/cut.md)
