# Was the wave strong enough?

> **[Traditional physics and experiments](../README.md)** · A model of the
> source, distance and detector response converts wave amplitude into a strength
> test.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[What carries the motion away?](wave_power.md) ·
[Data and calculation](../checks/strength_of_a_wave.md)

Listen to two neutron stars as they spiral together. If the wave carries away
the motion the stars are losing, there should be a connection between **how
quickly the pitch rises** and **how big a change our instruments record**.

Here are two tests with [GW170817](https://gwosc.org/events/GW170817/). In the
first we predict the strength of the wave from its pitch. In the second we use
the strength at lower pitches to predict the strength at higher ones. The second
test leaves the radial force law open.

## A prediction from the pitch

Use the [two doublings](../early_orbits/two_doublings.md) of the pitch from 25
to 100 cycles per second. In the smooth curve fitted to that recording, at 50
cycles per second the pitch rises by 1.30049 cycles per second each second.

Assume an inverse-square attraction, a nearly circular orbit and loss of energy
to the two
[changes of shape](../field/the_whole_step.md#which-way-does-the-wave-stretch).
The [leading calculation](wave_power.md#what-does-the-inverse-square-add) gives
the strain $h$ seen looking down the axis of the orbit,

$$
h=\frac{5}{24\pi^2 D}\frac{\dot f}{f^3}.
$$

Here $f$ is the pitch and $D$ is the distance expressed as a light travel time.
The two masses and the absolute strength of gravity have both disappeared.

[Cantiello and colleagues](https://arxiv.org/abs/1801.06080) used the variation
in brightness across the galaxy NGC 4993 to put it $40.7\pm1.4\pm1.9$
megaparsecs away. At that distance our predicted strain at 50 Hz is
**$5.24\times10^{-23}$**. This is the size of one component of the fractional
change, before accounting for the viewing angle and the orientation of the
instruments.

## Which way are we looking?

After the merger a jet became visible. Assume it pointed along the axis of the
orbit. [Gourdji and colleagues](https://arxiv.org/abs/2605.11437) used four
position measurements together with the rise and fall in brightness. At 40.7
megaparsecs their 68% interval for the angle was 18.3 to 20.3 degrees. Use its
midpoint, 19.3 degrees. This fit left the gravitational wave out. **The assumed
distance and the angle are linked.**

If $c$ is the signed cosine of the viewing angle, the two components of a
circular wave have amplitudes $h(1+c^2)/2$ and $hc$. They are a quarter cycle
apart. This follows by projecting the two arms of the orbit onto the sky. Use
the [known sky position and three antenna responses](three_receivers.md). We
tried both signs of $c$. Fitting a common wave instead of letting each station
choose its own complex amplitude cost 5.76 units of squared signal for one sign
and 114.18 for the other in the wider band. We used the better sign. The precise
orientation of the projected axes matters little this close to the pole.

## What the recording says

Look for the predicted pattern in the Hanford, Livingston and Virgo recordings
together. Take the best common phase offset. The measured strength divided by
the predicted strength tells us how much to change the distance to make the
strengths agree.

| Calculation                            | Band in Hz | Measured / predicted | Implied distance in megaparsecs |
| -------------------------------------- | ---------: | -------------------: | ------------------------------: |
| Use the fitted pitch and its slope     |     25–100 |                0.893 |                  $45.59\pm1.78$ |
| More detailed phase, leading amplitude |     25–400 |                0.892 |                  $45.62\pm1.37$ |
| Same phase, corrected amplitude        |     25–400 |                0.914 |                  $44.54\pm1.34$ |

![Stellar distance of 40.7 and wave estimates of 45.6, 45.6 and 44.5 megaparsecs.](../../figures/distance_from_a_wave.svg)

The wave is **weaker** than predicted at the central stellar distance. The
errors in the wave rows include only nominal instrument noise with the shape of
the signal fixed. The rows reuse the same data. We haven't fitted three separate
mergers.

The first row uses a [two-term phase curve](../checks/GW170817.md) fitted to the
first two instruments. The other rows borrow the
[more detailed phase calculation](../checks/tides.md). In the last row we also
borrowed the dominant amplitude correction through third post-Newtonian order
from [Damour, Nagar and Trias](https://arxiv.org/abs/1009.5998). These higher
terms have not been derived from the finite mark proposal.

In the Fourier calculation a real wave of slowly varying amplitude $h$ has
positive-frequency amplitude $h/(2\sqrt{\dot f})$ near the corresponding pitch.
Expanding the phase to second order around that point gives the factor
$1/\sqrt{\dot f}$. The 2 is from keeping the positive-frequency half of a real
oscillation. As a check, we made real time samples at all three sites for a
source at 40.700 megaparsecs. For both signs of rotation all three returned
distances were within 0.0002 megaparsecs of the input.

## Could the discrepancy rule this out?

If the galaxy were known to be exactly 40.7 megaparsecs away and the instruments
and templates exactly calibrated, there would be a problem. For the last row,
the amplitude difference is 3.14 nominal noise units. Only 6 of 1,292 earlier
noise projections had at least that big a component along the measured signal,
in either direction. For the first two rows the counts are 9 and 0. The earlier
trials overlap, and we don't fit the phase anew in each trial.

Several things matter before interpreting those numbers.

- The two stellar errors give a combined scale of 2.36 megaparsecs if we add
  their squares. Compare the last distance with the stellar one on this basis.
  The difference of 3.84 is about **1.41 combined error scales**. This treats
  the angle as fixed and is only a sensitivity check.
- For example, move the host to 43.06 megaparsecs. Decrease the jet angle in
  inverse proportion to the distance just to test its effect. A 4.1% increase in
  measured strain would now account for the remaining gap in the last row. The
  [discovery paper](https://arxiv.org/abs/1710.05832) gives amplitude
  uncertainty scales as large as 7% at the two US instruments and 10% at Virgo.
  We have no evidence that the particular shifts in this example occurred.
- In the second row, varying the angle over 17.8 to 22 degrees and turning the
  projected axes gives distances from 44.81 to 46.07. The earlier
  [Mooley et al.](https://arxiv.org/abs/2210.06568) range extends to 25 degrees.
  At that angle we get 43.81 to 44.01.
- Changing the noise estimation window, letting Earth turn during the signal or
  including light travel along the arms each changed the second and third
  distances by less than 0.3 megaparsecs. In the short band, remove the late
  data around an instrumental disturbance. The recordings before and after noise
  subtraction then give 45.01 and 45.52 megaparsecs.

The central values don't coincide. With the other uncertainties the discrepancy
isn't enough to reject this leading relation. A combined inference would need
the calibration history, jet model, waveform errors and correlations.

## Predict the late amplitude with no inverse square

There is a
[second relation](wave_power.md#what-can-we-test-without-choosing-a-radial-pull).
To leading order the wave amplitude divided by the pitch measures the angular
momentum still in the orbit. For a slowly shrinking circular pair the loss of
that angular momentum gives

$$
\frac{f_2}{h_2}-\frac{f_1}{h_1}=\frac{8\pi^2D}{5}\int_{t_1}^{t_2} f^3\,dt.
$$

Keep the stellar distance. Fit the initial amplitude and phase offset below 95
Hz. Predict a weighted combination of the recordings from 95 to 400 Hz. For
alternatives set the right hand side to zero, halve or double it, each time
fitting the initial conditions again. The
[weighted comparison](../checks/strength_of_a_wave.md#test-the-change-in-angular-momentum)
avoids dividing by a noisy strain sample.

| Change in $f/h$ | Predicted | Along prediction | A quarter cycle away | Earlier trials missing by at least as much |
| --------------- | --------: | ---------------: | -------------------: | -----------------------------------------: |
| None            |     29.70 |            22.36 |                 1.20 |                                 0 of 1,292 |
| Half            |     25.26 |            22.47 |                 1.23 |                               138 of 1,292 |
| As calculated   | **21.93** |        **22.49** |             **1.27** |                           **738 of 1,292** |
| Double          |     17.30 |            22.45 |                 1.33 |                                 0 of 1,292 |

Each row is in noise units for its own weighting. In each earlier interval we
added the proposed signal to the noise projections and repeated the early
amplitude and phase-offset fit. The detailed **pitch curve already used both
bands**. This is a check on the amplitude change conditional on that curve. The
alternatives vary the loss at fixed measured radiation. Changing a coupling that
enters both emission and response could cancel out of this comparison.

Repeat with the simpler pitch curve, using 25–50 Hz to predict 50–100 Hz. We
predict 19.86 and get 20.70 along the prediction and 1.74 across it. The shorter
band gives a much weaker test. Even zero change gives a discrepancy exceeded by
245 of the earlier trials.

This event gives evidence for a relation between the shape of the wave and what
the pair is losing. It doesn't supply the missing
[absolute pull of a kilogram](../strength/source_strength.md).

[All calculations](../checks/strength_of_a_wave.md) ·
[Sources](../verification.md#the-whole-step)
