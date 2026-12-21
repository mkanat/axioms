# How much weaker is the pull a millimeter farther away?

> **[Traditional physics and experiments](../README.md)** · The wheel geometry
> and measured torque constrain a proposed variation of attraction with
> distance.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

_Research notes, December 21, 2026_

Imagine two pieces of silicon, each about as wide as the head of a match. Leave
a gap a little over half a millimeter wide. Now increase that gap by nine tenths
of a millimeter. What fraction of the pull is left?

[An and colleagues](https://doi.org/10.1038/s41467-026-78187-4) measured
**44%**. If we take an inverse square of the two gaps we get **18%**. There's a
good reason to be wrong by that much even if we have the right Rule.

## What moved?

One piece, weighing about 7.6 milligrams, hung at the end of a balance. The
other was one of sixteen pieces around a wheel. One after another the pieces
passed the end of the balance. The experimenters measured how hard the balance
had to be held against the **changing** pull, at sixteen cycles per turn.

Different parts of the two pieces are different distances apart. At the smallest
gap each piece is about four gaps wide. Even a piece that's already passed the
balance is still pulling on it. It matters which way it pulls, where on the
balance, and at what point in the turn.

Divide each piece into little boxes. Add their contributions to the turning
effect, the torque. Do the same for the supports. Repeat around the turn and
keep just the part that oscillates sixteen times. The
[calculation](../checks/five_gaps.md) uses the published dimensions.

## Can we do it without knowing the strength of gravity?

Yes. Set the strength once to give the first reading. Use the same strength for
the other four. We only need relative amounts of silicon. An overall multiplier,
including the number of Entities per unit volume if that number is uniform,
cancels.

| Gap in mm | Measured torque | Inverse distance | Inverse square | Inverse cube |
| --------: | --------------: | ---------------: | -------------: | -----------: |
|     0.654 |  $11.16\pm1.07$ |            11.16 |          11.16 |        11.16 |
|     0.854 |   $9.80\pm1.06$ |             9.98 |           9.04 |         8.00 |
|     1.054 |   $7.47\pm1.19$ |             8.82 |           7.34 |         5.87 |
|     1.354 |   $6.16\pm1.11$ |             7.19 |           5.40 |         3.80 |
|     1.554 |   $4.94\pm1.17$ |             6.23 |           4.40 |         2.89 |

All torques are in attonewton meters. The printed uncertainties in
[Figure 3a](https://www.nature.com/articles/s41467-026-78187-4/figures/3) are
**twice** the combined measurement errors. The predictions share the uncertainty
of the first measurement. We account for that below.

![Three curves start at the same measured torque. The inverse square passes near the four later measurements. The inverse cube falls faster.](../../figures/five_gaps.svg)

The inverse square between individual bits of silicon leaves **39%** of the
signal. Even concentrating each piece at its center and rotating the sixteen
centers would give only **31%**.

## What if the first reading was high or low?

Let the strength take **any** positive value. Increase the error bars on all
five readings from zero until one strength works at all five gaps. How many
times the quoted one-standard-error size does that take?

| Pull between two little boxes a distance $r$ apart | Smallest multiplier |
| -------------------------------------------------- | ------------------: |
| $1/r$                                              |                1.46 |
| $1/r^2$                                            |                0.94 |
| $1/r^3$                                            |                3.20 |
| $1/r^4$                                            |                5.37 |

This test uses no assumption about correlations. To interpret a cutoff, suppose
each reported mean has a centered Gaussian error with the indicated spread and
the geometry is exact. Then a multiplier of 2.576 covers each true value with
99% probability. The chance of missing **any** of the five is at most 5%.
Several different powers survive.

Take the [two projections](../../rules/gravity_and_the_present.md) instead. The
shape of their pull is $1/(r^2+h^2)$, where $h$ is the gap on the time ruler
expressed in laboratory units. At $h=0.5$ mm the multiplier is 0.64. At $h=4$ mm
it is 3.60. These are trial lengths. We have no reason to identify either with a
tick. The experiment can constrain a **large** smoothing of the pull. It cannot
establish that $h$ vanishes or rescue the projection's
[orbital prediction](../early_rules/turning_points.md).

## Two reasons to be careful about the inverse cube

**Where were the faces?** Look at the first and fourth readings. Even with the
2.576 multiplier, the fourth has to be at least 37.7% of the first. The inverse
cube gives 34.1%. Increase the first gap and decrease the fourth by 20
micrometers each, the quoted size of a positioning error. The answer goes up to
36.3%. Opposite errors of 33 micrometers can get past this particular test. A
common offset in both gaps has much less effect.

**What did the instrument average?** Imagine an arrow pointing right. Give its
tip a random up or down shove. Either shove makes it longer. This matters
because the experimenters measured two components of the oscillation, took the
length of that arrow in each run, then averaged the lengths. A weak signal can
look too large.

We read all 46 statistical error bars for the nearest gap from Figure 3b. As a
check, combining the plotted results gives $11.14\pm0.28$ against the paper's
$11.16\pm0.27$ with statistical errors only. Now try the same distribution of
noise at the other gaps, with independent Gaussian noise of equal size in the
two components. The inverse-cube multiplier drops from 3.20 to **2.65**. Just 6%
more noise would bring it to the cutoff. For the inverse square the multiplier
drops to **0.71**.

This is a sensitivity calculation. We don't have the two signed components and
their uncertainties for each run at every gap. The authors make the underlying
data and code available on request. We cannot tell from the plots how large the
effect actually was.

**What survives here?** An inverse square works. A pure inverse fourth power
does poorly even with 20% more noise in this trial. I would set it aside. I
wouldn't decide between an inverse square and all its neighbors using this
experiment alone. A
[change in wheel speed](../early_rules/existing_experiments.md#does-the-previous-motion-matter)
also left the amplitude consistent with the first measurement.

[Geometry, noise and reproducible calculations](../checks/five_gaps.md) ·
[Sources](../verification.md#five-gaps)
