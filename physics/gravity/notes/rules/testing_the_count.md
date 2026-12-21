# Can a fall tell us how long the first ruler was?

> **[Proposed Rules](README.md)** · These are hypothetical measurements under a
> gap-counting Rule with fixed membership during a trial.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Put the same source at $R$, $2R$ and $4R$ from a probe. Suppose the second pull
is $16/27$ of the first. The [Rule that counts ruler gaps](counting_gaps.md)
gives only **two possibilities** for the third pull. It must be $1/4$ or
$54/125$ of the second.

The fraction $16/27$ is an example of a possible reading. We have no measurement
of it. Here is how to do the test without knowing the strength of gravity, the
size of a ruler gap or the Entity count of either body.

## Double the distance

Start with one Entity on each side. Measure the source's contribution to the
probe's change of step along the line between them. Write $A(R)$ for the
magnitude of this reading, with the same positive gain throughout.

We can cancel a fixed background. Release the probe from the same place each
time, once with the source on its right and once with the source on its left.
Keep right positive in both runs. The readings are $B+A(R)$ and $B-A(R)$.
Subtract them and we can use $2A(R)$ in all the ratios below. Anything that
moves with the source, including its support, can contribute to the difference.

Suppose $n$ ruler gaps first span $R$. How many span $2R$? We know
$(n-1)h<R\le nh$. Double all three lengths. The new count is either $2n-1$ or
$2n$. Call it $k$. Since the pull is proportional to $R/n^3$,

$$
\frac{A(2R)}{A(R)}=2\left(\frac{n}{k}\right)^3.
$$

| First count $n$ | If $k=2n$ | If $k=2n-1$ |
| --------------: | --------: | ----------: |
|               1 |     $1/4$ |         $2$ |
|               2 |     $1/4$ |     $16/27$ |
|               3 |     $1/4$ |    $54/125$ |
|               4 |     $1/4$ |   $128/343$ |

Read the last column as $2/(2-1/n)^3$. It decreases strictly toward a quarter.
So any allowed ratio other than a quarter identifies **both** counts. A reading
of exactly one half, for example, falls between two entries and would rule out
this model under the test conditions. With an uncertainty interval wholly
between $54/125$ and $2$, the only possible entry is $16/27$. If the interval
includes it, we can already predict the two options for the next reading.

In the opening example the first count is $2$ and the second is $3$. So
$1<R/h\le 3/2$. On doubling again the third count must be $5$ or $6$.

| Third count | Third pull divided by second | Range for $R/h$  |
| ----------: | ---------------------------: | ---------------- |
|           5 |                     $54/125$ | $1<R/h\le 5/4$   |
|           6 |                        $1/4$ | $5/4<R/h\le 3/2$ |

Once we know a count, each further doubling tells us **which half** of the
remaining interval contains $R/h$. With exact readings we could narrow the
interval as far as we liked. With finite precision the allowed ratios eventually
crowd together near a quarter.

If we keep getting a quarter from the start, we may never learn the first count.
Every whole number of ruler gaps gives that result forever.

## What if the probe is an atom?

Allow the probe to contain $M$ Entities and the source $N$. Use the
[mean steps](inertia.md#what-if-the-members-move-differently) and call their
mean positions $X,Y$. For now suppose every pair across the two groups has the
same gap count $n$. For a probe member at $x_i$, add the contributions from all
the source members at $y_j$.

$$
\sum_{j=1}^N\frac{y_j-x_i}{n^3}
=\frac{N}{n^3}(Y-x_i).
$$

Average over the probe. Its own internal pairs cancel. We get

$$
\boxed{\Delta^2 X\big|_{\text{source}}=\frac{N}{n^3}(Y-X)}.
$$

The source count remains. The probe count drops out. Different atoms can contain
different numbers of Entities. This calculation assumes fixed membership over
the readings and no sharing of steps across the two groups.

For the distance test take $R$ to be the distance between the means. At each
setting require **both** that distance and every cross-pair distance to give the
same count there. A small source near a jump can fail this test.

If we also know the actual change of step per tick in units of $R$, we can
multiply that fraction by $n^3$ to get $N$. For two freely moving groups, the
change in the step of their relative position instead gives $N+M$ with the
inward direction taken as positive. A common unknown gain cancels in the ratios
but prevents this absolute count.

## Three equally spaced probes

Now allow each source Entity $j$ its own count $n_j$. Suppose it gives that same
count for every member of each of three probes. Its contribution to a probe at
mean position $X$ is

$$
\frac{y_j-X}{n_j^3}.
$$

When we go from the lower probe to the middle one, this expression changes by
exactly the same amount as when we go from the middle probe to the upper one.
This holds separately for each source Entity. Add them all.

**The second spatial difference of the pull is zero.** A nonzero difference at a
single reading would require at least one count to differ across the probes,
another contribution, or a failure of the proposed Rules. A change of count
alone need not give a signal. Different contributions can cancel.

The
[2015 experiment](../traditional/laboratory/atom_experiments.md#what-the-two-measurements-subtract)
combines phases from three moving clouds. Our cancellation carries through a
common weighted sum if its conditions hold at every sampled position and time.
We have yet to establish the gap counts along those flights, isolate the
cylinder contribution or derive the phase response. The reported phase alone
cannot tell us which counts the apparatus sampled.

[CountingGaps.lean](../checks/CountingGaps.lean) checks the doubling test, the
two possible third readings, the average over a probe and the cancellation for
three probes with possibly different numbers of members.
