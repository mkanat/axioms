# Can the low notes of a merger predict the high notes?

> **[Traditional physics and experiments](../README.md)** · The forecast uses a
> waveform model and measured portions of a merger.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[Seven falling balls](../field/falling_probes.md) ·
[The neutron stars](deforming_stars.md) ·
[Data and calculation](../checks/merger.md)

Two black holes spiral together. The signal rises in pitch. For a brief time
there is only one hole and it rings. Can we hear enough of the rise to predict
what comes next?

We used the recordings of [GW150914](https://gwosc.org/events/GW150914/) in
Hanford and Livingston. We made a deliberately simple choice for the source.
Give the two holes the same strength, start them without spin and let them
approach on a nearly circular orbit. This leaves **one scale** for the shape of
the whole signal.

## What sets the pitch?

In the [smooth Rule](../field/ten_velocities.md), empty space satisfies
$R_{\mu\nu}=0$. Enlarge every length and every duration in a solution by the
same factor. Each term in $R_{\mu\nu}$ gets divided by the square of that
factor, so we still get zero. A pair twice as large goes through the same
motions at half the frequency.

Take one [published numerical solution](https://doi.org/10.5281/zenodo.3312723)
of these equations, SXS:BBH:0001. Use its dominant wave. The computation follows
about 28 orbits, the merger and the settling. We use the same solution for every
part of the test.

Call the time corresponding to one unit in that calculation $\mathcal T$. It
includes any overall stretching of the signal on the way here. At frequency $f$
we predict the following complex amplitude in detector $j$,

$$
h_j(f)=C_j\,\widetilde h_{22}(\mathcal T f)\,\exp(-2\pi i f t_j).
$$

Each site gets its own arrival time $t_j$, amplitude and phase, the latter two
in $C_j$. We don't predict the direction or distance to the pair. We also don't
need to assign a number of kilograms to either hole.

## Fit one band. Put the fit away.

Fit just **35 to 100 Hz**. Keep the scale, arrival times, phases and amplitudes
fixed. Now open the band from **100 to 350 Hz**. How much of the predicted
pattern is in it?

Measure strength in units of detector noise. Project the recording onto the
prediction and onto a copy a quarter cycle out of step. We expect the second
projection to average zero if we have the phase right. Each row is normalized
separately.

| Detector   | Expected | Measured along prediction | A quarter cycle away |
| ---------- | -------: | ------------------------: | -------------------: |
| Hanford    |    13.62 |                     13.56 |              $+1.60$ |
| Livingston |    10.49 |                      8.26 |              $-4.89$ |
| Combined   |    17.20 |                     15.78 |              $-1.72$ |

The large Livingston error deserves a check. A small error in the arrival time
matters more at the higher frequencies. A millisecond, for instance, is a
quarter of a cycle at 250 Hz.

Put the best whole-band signal into **496 other eight-second stretches** of the
two recordings. Find the best low-frequency fit from scratch each time and use
it to forecast the high frequencies. In 271 trials Livingston's quarter-cycle
error was at least as large in magnitude as in the actual recording. Even with
the exact simulated shape put in, this accuracy is quite ordinary.

We can also ask what scale each band would have picked separately.

| Frequencies used | $\mathcal T$ in microseconds | Hanford offset in ms | Livingston offset in ms |
| ---------------- | ---------------------------: | -------------------: | ----------------------: |
| 35 to 100 Hz     |                       352.70 |                23.72 |                   15.73 |
| 100 to 350 Hz    |                       338.79 |                24.08 |                   17.17 |
| 35 to 350 Hz     |                       347.59 |                23.80 |                   16.80 |

The offsets are from GPS second 1126259462.4. The last row puts Hanford **7.00
ms later**, in agreement with the
[published $6.9^{+0.5}_{-0.4}$ ms](https://arxiv.org/abs/1602.03837). The scale
discrepancy between the first two rows was equaled or exceeded in 247 trials.
Giving each band its own fit improved twice the log likelihood by 1.64. In 488
trials the improvement was at least that large.

## How little can we listen to?

Move the dividing line and start again. The gain measures how much better we
predict the rest of the recording than if we put **zero** signal there. For a
prediction of strength $a$ and a measured component $z$ along it, the gain in
log likelihood under a Gaussian noise model is $az-a^2/2$.

| Fit up to | Expected | Measured along prediction |      Gain | Trials with negative gain |
| --------- | -------: | ------------------------: | --------: | ------------------------: |
| 80 Hz     |    18.40 |                      1.53 | $-141.03$ |                313 of 496 |
| 100 Hz    |    17.20 |                     15.78 | $+123.45$ |                 98 of 496 |
| 200 Hz    |     8.48 |                      8.88 |  $+39.31$ |                  1 of 496 |

**The 80 Hz forecast fails.** Its low-frequency fit puts the Hanford peak about
four milliseconds early relative to the joint fit. A failed forecast this way is
common even in the trials containing the assumed signal. The
[calculation](../checks/merger.md#sensitivity-and-settling) gives ten choices of
dividing line and checks the sensitivity to both the simulation and the noise
estimate. These are repeated explorations of one event with a common estimate of
detector noise.

Using the 100 Hz fit, the simulated remnant rings at about 249 Hz with its
amplitude falling by a factor of $e$ in 4.2 ms. Moving the interval used to
measure that ringing gives 246–251 Hz and 3.94–4.35 ms. These numbers describe
the **simulation**. The two frequency bands overlap in time. This comparison
alone cannot isolate the ringing in the data or tell us that the original holes
were equal.

## Do changes in the comparison travel like light?

A different pair gives us a much longer baseline. The
[neutron-star signal GW170817](deforming_stars.md) was followed by gamma rays
$1.74\pm0.05$ seconds later. Denote the lag at emission, expressed in our
received units, by $l$. To first order for a nearby source at distance $D$,

$$
\frac{v_{\mathrm{GW}}-c}{c}\simeq\frac{c}{D}
\left(\Delta t_{\mathrm{arrival}}-l\right).
$$

The [joint analysis, Section 4.1](https://arxiv.org/abs/1710.05834) used a
conservative distance of 26 megaparsecs and allowed the photons to leave zero to
ten seconds later. The resulting interval is about $-3\times10^{-15}$ to
$+7\times10^{-16}$.

Our smooth Rule gives **zero** because the wave equation for the comparisons and
the limiting step for light have the same cone. It requires an emission lag of
about 1.74 seconds in received units. A model of the source would have to
explain the lag. The observation is compatible with equal speeds under the
stated assumptions. It doesn't resolve how a disturbance is passed on at a
single new present.

[Reproduction](../checks/merger.md) · [Source checks](../verification.md)
