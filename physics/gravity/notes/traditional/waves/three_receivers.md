# Can three receivers hear just two changes?

> **[Traditional physics and experiments](../README.md)** · The polarization
> test uses detector responses, propagation delays and measured waveforms.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[The wave Rule](wave_at_a_mark.md) ·
[Calculation and recordings](../checks/polarization.md)

In the [falling cloud](pulse_calculation.md), a passing plane wave can stretch
one diameter and squeeze the perpendicular one. Turn the axes 45 degrees and
repeat. Any small transverse change allowed by the vacuum Rule is a combination
of those two.

This puts us in an interesting position with **three** detectors. Given the
direction to a merger we can combine the three recordings in just the right
proportions to make both changes disappear. If we can still hear the merger in
that combination, we have a problem.

## What happened on August 17, 2017?

Use the [optical position](https://arxiv.org/abs/1710.05452) of the neutron-star
merger GW170817. Take the [open recordings](https://gwosc.org/events/GW170817/)
from Hanford, Livingston and Virgo. Move the signals to the same arrival time.
Try canceling each proposed kind of wave and look for the
[chirp we measured earlier](deforming_stars.md) in what's left. A small score
means little of that chirp remains.

![The tensor cancellation score lies inside the ordinary range of earlier noise. Both other scores exceed all earlier comparison values.](../../figures/three_receivers.svg)

| Assume the whole wave consists of                                 | Score at the merger | Earlier scores at least this large, out of 1,292 |
| ----------------------------------------------------------------- | ------------------: | -----------------------------------------------: |
| The two transverse distortions above, called tensor modes         |                0.90 |                                              879 |
| Two shears involving the direction of travel, called vector modes |                9.05 |                                                0 |
| Equal expansion across the wave, a scalar mode                    |               10.30 |                                                0 |

**The two changes suffice for this test.** Drop these pure vector and pure
scalar alternatives with the stated propagation and detector response. A small
admixture of another mode could escape the test. Even a large signal in the same
detector combination as the two distortions would be invisible to it.

The earlier scores use the same operation on other times in the recordings.
Nearby trials overlap, the phase filter was learned from this event and the
noise can change. These are diagnostic counts. We haven't obtained a false alarm
probability by dividing by 1,292.

## How the cancellation works

Let $p,q$ be perpendicular unit directions across the wave. For a detector with
arms $a,b$, put $D=(aa^{\mathsf T}-bb^{\mathsf T})/2$. Light traveling along an
arm samples the change along that arm twice, going out and coming back. For
waves much longer than the arms the two responses are

$$
F_+=p^{\mathsf T}Dp-q^{\mathsf T}Dq,\qquad
F_\times=2p^{\mathsf T}Dq.
$$

Assemble the three readings of each into a column. For one choice of $p,q$ we
get

| Station    | Arrival relative to Earth center, ms |   $F_+$ | $F_\times$ |
| ---------- | -----------------------------------: | ------: | ---------: |
| Hanford    |                               18.794 |  0.0793 |     0.8856 |
| Livingston |                               15.501 |  0.1315 |    −0.7391 |
| Virgo      |                               −6.391 | −0.1608 |     0.2579 |

Take the cross product of the columns. The resulting three coefficients kill
either component of the wave and therefore any mixture, even if the components
have quite different shapes. The known optical position is important. It fixes
the delays and the two columns independently of the wave amplitudes.

For the vector test use $2p^{\mathsf T}Dn,2q^{\mathsf T}Dn$ with $n$ the unit
source direction. For the scalar test just Hanford and Livingston suffice. Use
$p^{\mathsf T}Dp+q^{\mathsf T}Dq$. A longitudinal stretch has the opposite
response for equal arms in this limit. We use a simple version of the
[null stream method](https://arxiv.org/abs/2003.07375). The separate
[collaboration analysis](https://arxiv.org/abs/1811.00364) used a Bayesian
waveform fit and also preferred the tensor response at the known position.

## What if some frequencies were lost?

[Svidzinsky and Hilborn](https://arxiv.org/abs/1804.03520) reached the opposite
conclusion. They considered the signal reduced in parts of the Livingston
recording. They estimated its amplitude where they could see it clearly and took
different intervals at the other detectors. Their quoted Hanford to Livingston
amplitude ratio is $0.65\pm0.15$ at 95% confidence.

We can check two things separately.

**Did subtracting instrumental noise make a large difference?** We downloaded
the three recordings from **before** that subtraction. There's an instrument
glitch at Livingston. For a direct comparison use the same time window around
the glitch in both releases. Use the same filter and the same frequency weights
on Livingston both times.

| Frequencies                                    | Change in complex amplitude relative to the earlier magnitude |
| ---------------------------------------------- | ------------------------------------------------------------: |
| 25–400 Hz                                      |                                                         0.46% |
| 51–115 Hz                                      |                                                         0.53% |
| The selected Livingston bands inside 51–115 Hz |                                                         0.95% |
| The rest of 51–115 Hz                          |                                                         0.15% |

The large difference between the selected bands and their neighbors was already
there in the earlier recording. This check concerns the change between the
releases. It can't diagnose a problem common to both.

**Does choosing where to measure matter?** In the cleaned recording the ratio
from a common 25–400 Hz band is 1.13. Giving each detector the different
intervals in the paper changes our estimate to 0.90. This uses our own
estimator. It doesn't reproduce the paper's time-domain procedure.

Keep just the three Livingston widths, 6, 9 and 20 Hz, in that order. Move them
among the whole-Hz positions from 51 to 115 Hz. For each set compare the complex
amplitude in the chosen intervals with that in the remainder, in units of the
expected noise. An ideal signal of the assumed shape cancels exactly from this
difference.

- Freeze the published intervals. The observed difference scores 4.04. None of
  the 1,292 earlier trials reaches that value.
- Allow all 4,960 placements in each earlier trial. **187** trials reach 4.04.
  If we optimize the event too, it scores 4.50 and **52** earlier trials reach
  that value.

This shows how much the comparison can move when the choice depends on the data.
We don't know the full selection procedure that generated the published
intervals. The scan illustrates one possible choice.

## Could the instruments change our answer?

| Check with the same frequencies at each site                       | Tensor residual | Vector residual |
| ------------------------------------------------------------------ | --------------: | --------------: |
| Original data, end before the glitch, 25–95 Hz                     |            1.15 |            5.40 |
| Cleaned data, same early cut                                       |            1.55 |            5.70 |
| Original data, mask the glitch at all three sites, 25–400 Hz       |            1.15 |            6.41 |
| Cleaned data, same mask                                            |            1.14 |            7.23 |
| Cleaned data, no mask, 25–400 Hz                                   |            0.90 |            8.93 |
| Cleaned data, 20–800 Hz, allow for Earth's rotation and arm travel |            0.89 |            9.05 |

As a stress test we also gave each instrument a separate amplitude and phase
correction in each of six frequency ranges. Using the
[discovery paper's uncertainty scales](https://arxiv.org/abs/1710.05832) as
bounds, the vector score cannot fall below 6.65 with the filter and noise
weights frozen. Real calibration uncertainty is frequency dependent and
probabilistic. The calculation gives a bound under those particular assumptions.

This test is independent of the normalization of gravitational strength. Either
waveform may be multiplied by any common factor and it still cancels. The result
supports one consequence of the proposed Rule. It cannot distinguish the Rule
from another description with the same two responses, including ordinary general
relativity.

[How to repeat the calculation](../checks/polarization.md) ·
[Sources and bibliography](../verification.md#three-recordings-of-gw170817)
