# What happens over four doublings?

> **[Traditional physics and experiments](../README.md)** · This comparison uses
> four measured intervals and a law relating the orbit to the signal.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

In the [first part of the recording](two_doublings.md) we saw a small departure
from the leading law. When the signal rose from 50 to 100 cycles per second, it
took about **45 milliseconds longer** than we would have expected from the
previous doubling.

What happens if we start the same test at 100 cycles per second?

| Starting frequency | First doubling | Next doubling from the leading law | Next doubling from the fit |
| -----------------: | -------------: | ---------------------------------: | -------------------------: |
|              25 Hz |      76.9641 s |                          12.1211 s |                  12.1662 s |
|             100 Hz |       1.9122 s |                           0.3012 s |                   0.2962 s |

This time it takes about **5 milliseconds less**. The departure changes
direction. The stars are spiraling together faster and faster throughout both
parts of the recording.

## One requirement for the next equation

At any starting frequency $F$ let $D(F)$ be the time it takes to get to $2F$.
Divide the actual time for the next doubling by the leading prediction based on
the first,

$$
R(F)=2^{8/3}\frac{D(2F)}{D(F)}.
$$

Our two fits to [GW170817](https://gwosc.org/events/GW170817/) give

$$
\boxed{R(25)\simeq1.0037,\qquad R(100)\simeq0.9837.}
$$

This is a test without a mass, a tick duration, a ruler length or a fitted
strength of gravity. Changing the unit of time changes neither ratio.

In the
[timing calculation](chirp_calculation.md#why-equal-counts-give-the-longest-time),
$H$ measures how much time the signal spends near each frequency relative to the
leading law. If $H$ only increases, every $R$ is at least one. If $H$ only
decreases, every $R$ is at most one. Our fits point to **a rise followed by a
fall** in $H$ somewhere in this range. They don't locate a unique peak.

That lets us set aside any single correction of the form $H=1+a f^p$ over the
whole range, whatever the sign or size of $a$ and $p$. This is a statement about
the resulting sweep. Even a simple Rule for changing the step can have more
complicated consequences for $H$.

## When does the sign change?

We can also start the test at **50 Hz**. That compares the two middle intervals,
from 50 to 100 and from 100 to 200. We
[fitted this stretch on its own](../checks/GW170817.md#a-separate-search-from-50-to-200-hz).
It uses frequencies from both of the previous tests.

| Starting frequency |   25 Hz |   50 Hz |  100 Hz |
| ------------------ | ------: | ------: | ------: |
| Both detectors     | 1.00372 | 0.99787 | 0.98366 |
| Hanford            | 1.00380 | 0.99839 | 0.98191 |
| Livingston         | 1.00373 | 0.99767 | 0.98525 |

The middle fit gives 12.16635 and 1.91200 seconds. The relative duration has
already started to fall. In twelve earlier stretches of noise, a test signal
with that fitted phase gave ratios from 0.99694 to 0.99894. A signal with a true
ratio of one gave 0.99860 to 1.00121. The ranges overlap. These averages over
whole intervals leave room for different frequencies at which the turn itself
might occur.

## Could the method be giving us the reversal?

We chose the later band after the first test. We reused the
[cleaned strain files](https://doi.org/10.7935/K5B8566F), this time fitting 100
to 400 Hz in a 16-second record starting 1834 seconds into each file. The
frequency bands are disjoint. We started a new search with its own amplitudes,
phases, time offsets and two phase coefficients. The early fit doesn't tell the
later fit when to reach 100 Hz.

| Fit                             | $R(25)$ | $R(100)$ |
| ------------------------------- | ------: | -------: |
| Both detectors                  | 1.00372 |  0.98366 |
| Hanford                         | 1.00380 |  0.98191 |
| Livingston                      | 1.00373 |  0.98525 |
| Both, with an extra phase power | 1.00400 |  0.98353 |

The individual fits start near the joint solution for their band. The
[release notes](https://gwosc.org/events/GW170817/) describe a short disturbance
in Livingston about 1.1 seconds before the collision, removed from these files.
Even cutting out a further 0.7 seconds around that time in Livingston and
tapering the edges gives $R(100)=0.98283$. Changing the length of the noise
estimates gives 0.98450 and 0.98426.

As another check we let all **four** intervals have separate phases and passage
times. In each one we fitted just a single multiple of $f^{-5/3}$ in the phase,
plus the offset terms. Expressed using the same reference of 50 Hz, the four
multipliers are 2712.5, 2721.2, 2714.3 and 2672.1. The rise and fall are visible
even when each interval has to stand on its own.

Finally we tried three simulated signals at the strength of the event, each in
twelve earlier stretches of the recordings. We repeated the full search over the
later band each time.

| What we put in                                    | Range of recovered $R(100)$ |
| ------------------------------------------------- | --------------------------: |
| The later fitted phase                            |          0.97648 to 0.99244 |
| The leading power alone                           |          0.99713 to 1.00499 |
| A trend of similar size in the opposite direction |          1.00965 to 1.01886 |

These are recovery checks on the method. The ranges summarize twelve trials
each. They do not give a confidence level for the reversal. This is one event,
and we have the same
[limitations on interpreting its motion](two_doublings.md#what-did-we-actually-test)
as before. In particular, an unmodeled change in the signal as it travels, or in
how the bodies produce it, could also affect the timing.

We [tried the same two ranges in a second recording](second_recording.md). Both
changes go the same way there, but the smaller one is easy to lose in the noise.

## Can the old geometry give us both signs?

Yes. We tried
[projecting the loss onto the diagonal of a recorded step and back](projection_test.md).
That can produce the reversal. It misses the size of the effect when we require
the same two counts throughout.

We also tried [comparing the pair with its own past](round_trip.md). The first
two corrections give a surprisingly close fit to the three ratios. The full
proposal gives a different answer.

[Reproduce the later fit](../checks/GW170817.md#two-more-doublings) ·
[Source checks](../verification.md#timing-the-two-doublings)
