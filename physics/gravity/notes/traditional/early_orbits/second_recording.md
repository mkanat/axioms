# Does the reversal show up in another recording?

> **[Traditional physics and experiments](../README.md)** · A second detector
> event tests the same assumptions about frequency evolution.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The [first recording](four_doublings.md) suggests that the time needed to double
in frequency first rises and then falls relative to the leading approximation.
We checked another event,
[GW190425](https://gwosc.org/eventapi/html/GWTC-2.1-confident/GW190425/v3/),
using Livingston's detector.

The best fits give the same two signs. **This is a weaker check.** We can lose
the small rise in the noise even when we put it into a simulated signal
ourselves.

## The same question twice

Use the time to double in frequency to predict the time for the **next**
doubling. Divide the fitted time for the next doubling by that prediction. A
ratio above one means that the second interval took longer than expected.

| Frequency range | First interval | Second interval | Ratio in GW190425 | Ratio in GW170817 |
| --------------- | -------------: | --------------: | ----------------: | ----------------: |
| 25 to 100 Hz    |       53.750 s |         8.489 s |            1.0028 |            1.0037 |
| 100 to 400 Hz   |        1.332 s |         0.203 s |            0.9661 |            0.9837 |

We kept the two frequency ranges from the first event. We fitted each
separately, with no shared arrival time, phase or estimate of the size of the
orbit. They placed the passage through 100 Hz about nine milliseconds apart. The
table gives our own estimates from the
[public recording](https://doi.org/10.7935/qf3a-3z67). The interval columns
refer to GW190425. The ratios use the times before rounding.

## What about other disturbances?

[Abbott and colleagues](https://arxiv.org/pdf/2001.01761#page=7) reported a
short disturbance in Livingston about a minute before the collision. We repeated
the search after cutting out four seconds around that time, tapering the edges
over another half second on each side. The early ratio changed from 1.0028 to
1.0025.

We also tried removing two seconds with different data quality flags, changing
the length of the noise estimates, doubling the record length and using a
constant signal amplitude in the frequency domain. Both signs survived those
variations.

## Can we recover an effect this small?

In each band we made a test signal with the fitted phase and strength. We put it
into twelve earlier stretches of the same recording, one at a time. We repeated
the search from the beginning. For comparison we also searched the same
stretches with no signal added and with a signal following only the leading
power.

In the early band, the search picked an unrelated peak in **four of the twelve**
trials. We found the same peaks when we searched those stretches without adding
a signal. Of the eight trials that found the passage through 100 Hz within a
tenth of a second of the injected time, **two gave the wrong sign**. The
recovered ratios for the other signal, with a true ratio of one, overlapped the
event estimate.

The later band did better. Eleven trials found the passage within a tenth of a
second and all eleven recovered a ratio below one. The twelfth found a different
peak even in the absence of an added signal.

We used the time difference to describe where the search landed. All
[trial results](../checks/GW190425.md#earlier-records) are included. We have too
few trials to assign a confidence level. We keep GW170817 as our main test of a
Rule that might explain the reversal.

[Calculation](../checks/GW190425.md) ·
[Data and sources](../verification.md#the-second-recording)
