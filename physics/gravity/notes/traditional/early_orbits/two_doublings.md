# How long does it take the signal to double in frequency?

> **[Traditional physics and experiments](../README.md)** · Measured frequency
> intervals test a proposed law for the shrinking orbit.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The [Double Pulsar](orbit_and_shape.md) gave us a way to predict how much
shorter each trip around the orbit would be. Our first approximation worked
there. What happens when the two stars get much closer together?

On August 17, 2017, two detectors recorded a different pair of neutron stars
spiraling together. We can
[download the recordings](https://gwosc.org/events/GW170817/) and listen for a
pattern that repeats faster and faster.

Start when the pattern repeats 25 times a second. How long does it take to reach
50? Then how long to reach 100?

| Interval  | From our fit to the recordings |    From the proposed Rule |
| --------- | -----------------------------: | ------------------------: |
| 25 to 50  |                  76.96 seconds | Use this to set the scale |
| 50 to 100 |                  12.17 seconds | **At most 11.72 seconds** |

Our [proposal](shape_rule.md#one-proposed-step) gave the first term for each of
two effects. We tried letting those two terms alone govern the whole motion.
Even in the best case the signal gets there **0.45 seconds too soon**. We can
drop that proposal as a complete Rule.

## Why can't we change the counts?

The two stars are Collections. Give each as many Entities as we like. We can
also leave open how long a tick takes and how the original ruler compares with
the gap between presents.

Once we require the first doubling to take 76.96 seconds, all that freedom
leaves us with **one choice** affecting the second doubling. How unequal are the
two counts? The
[calculation](chirp_calculation.md#why-equal-counts-give-the-longest-time) gives
the longest time when they are equal. Making one count three times the other
shortens it to 11.67 seconds.

There is a simpler way to see the trouble. Keep just the leading approximation
to the rate of change. Divide the first interval by $2^{8/3}$ to get the second.
That would give **12.12 seconds**. Our two terms together shorten this interval
as the stars come closer. The signal points a little the other way.

![The two curves agree at 25 and 50 cycles per second. At 100 the two terms give a time 0.404 seconds earlier than the leading approximation. The fitted signal arrives 0.045 seconds later than that approximation.](../../figures/two_doublings.svg)

_Figure 1._ Start both curves at the same time at 25 Hz and make both take the
same time to reach 50 Hz. The horizontal zero line is the leading approximation.
The curves show the differences from that reference at each frequency. The solid
curve is a fit to [GW170817](https://gwosc.org/events/GW170817/).

## Can we trust those times?

Neither detector prints out the time at which the signal reaches 50 cycles per
second. Each records a small changing strain buried in noise. We fit the pattern
of repetitions, allowing it to speed up either more or less than the leading
approximation would give.

| Recording     | First doubling | Second doubling |
| ------------- | -------------: | --------------: |
| Hanford       |       76.952 s |        12.165 s |
| Livingston    |       76.965 s |        12.167 s |
| Both together |       76.964 s |        12.166 s |

The extra digits show what changed between fits. They give no guarantee of
accuracy. Allowing the curve one more bend gives 76.911 and 12.161 seconds.

**Would the analysis give us 12.17 seconds even if our Rule were right?** We
followed the two stars numerically under the proposed Rule, made a signal from
their motion and added it to twelve earlier stretches of the same detector
recordings. We started the search over each time. All twelve answers for the
second doubling fell between **11.713 and 11.722 seconds**.

We also
[timed three short pieces separately](chirp_calculation.md#three-short-pieces).
Livingston gives the same problem for the Rule. In Hanford one of those pieces
is too weak to identify reliably on its own.

## What did we actually test?

We assumed that the pair moves in nearly circular orbits, with many ticks per
orbit and little change on each trip. We neglected spin, tides and outside
bodies. We took the signal to follow the turning line twice per orbit and to
reach us without a frequency-dependent delay. We used a fixed conversion between
ticks and detector seconds. A common stretch of the whole recording cancels from
the comparison.

These are our estimates from the
[public data](https://doi.org/10.7935/K5B8566F). The
[LIGO and Virgo analysis](https://arxiv.org/pdf/1811.00364#page=2) asks
different questions. The tests here give us a reason to stop pursuing this
particular extrapolation. The leading Double Pulsar calculation stands.

## What happens later in the same recording?

We [repeated the test from 100 to 400 Hz](four_doublings.md). The small
departure from the leading law changes direction. That gives us a second
requirement for a Rule.

## Where to look next

Imagine two ways to make the stars spiral together. We could change the pull
toward each other. Or we could change how quickly they give up the sideways
motion that keeps them apart.

There is a surprise in the [algebra](sideways_loss.md). A small change in the
inward pull changes both the size of a circular orbit and the amount of sideways
motion the pair has to lose to get to the next one. To first order these effects
cancel in the timing comparison if we hold the loss Rule fixed in the sense
explained there.

This suggests a [test using the strength of the signal](signal_strength.md) to
measure how much sideways motion the pair gives up. In this recording the
difference between two candidate signal strengths is smaller than the noise.

[Calculation and checks](chirp_calculation.md) ·
[Run the analysis](../checks/GW170817.md) ·
[Sources](../verification.md#timing-the-two-doublings)
