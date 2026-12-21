# Can the equation predict the part we left out?

> **[Traditional physics and experiments](../README.md)** · Held-out waveform
> data test the fitted binary model.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[The idea](round_trip.md) · [Derivation](return_calculation.md) ·
[Code and results](../checks/returns.md)

We tried to describe the entire sweep from 25 to 400 Hz with
[one short equation](round_trip.md#what-the-equation-says). We could do that
about as well as a more flexible fit. Then we asked it to predict the signal on
either side of that range. The extrapolation was less successful.

## One pair of counts for all four doublings

At 50 Hz let $Y=y(50\ \mathrm{Hz})$. Write $q=f/(50\ \mathrm{Hz})$. Use the
[Fourier phase convention](chirp_calculation.md#getting-the-times-from-the-recordings)
from the first test. The short equation gives the following factor in the phase
curvature,

$$
K(q)=A+Bq^{2/3}+Cq,\qquad
A=\frac{3}{128\eta Y^{5/2}},\quad B=3AY,\quad C=-4\pi AY^{3/2}.
$$

Here $A,B,C$ label the powers directly. The earlier two-power fits used a
different basis. Each detector gets its own complex amplitude and time shift. We
use the same frequency dependence $f^{-7/6}$ for the Fourier amplitude
throughout. We can fit $A,B,C$ independently, or require the equation to hold.
In the latter case we get an immediate check that doesn't need a scale,

$$
\boxed{\frac{-C\sqrt A}{B^{3/2}}=\frac{4\pi}{3\sqrt3}\simeq2.4184.}
$$

We also need $0<\eta=N_A N_B/(N_A+N_B)^2\le1/4$. We treat this fraction and $Y$
as continuous in the fit. We have no independent measurement of the counts or of
$U/h$.

Here are the results from [GW170817](https://gwosc.org/events/GW170817/) and the
[second recording](second_recording.md). The scores are the sizes of the matched
signals in noise units. A larger score means the phase picks out more signal. We
compare scores within each row.

| Event    |     $Y$ | $\eta$ | Score with the equation | Score with three free coefficients | Ratio from free coefficients |
| -------- | ------: | -----: | ----------------------: | ---------------------------------: | ---------------------------: |
| GW170817 | 0.01850 | 0.1896 |                  33.288 |                             33.310 |                         2.49 |
| GW190425 | 0.02131 | 0.1909 |                  11.852 |                             11.855 |                         2.38 |

For GW170817 we used both detectors in a 256-second stretch starting 1594
seconds into the cleaned files. For GW190425 we used Livingston in the same
128-second stretch as in the earlier test. Cutting out the
[disturbance in that file](second_recording.md#what-about-other-disturbances)
changes $\eta$ to 0.1908. We fitted each event separately. The close values of
$\eta$ do not establish a common count ratio. A different law for the phase
could assign different counts to the same signal.

We chose the equation after seeing the
[three comparisons](four_doublings.md#when-does-the-sign-change) in GW170817 and
the separate fits to GW190425. A close fit here tells us the equation describes
something in the data. It gives little evidence for any particular way to
compare earlier positions.

We can also
[use the last column to estimate how far back the comparison goes](how_far_back.md)
if we keep the work assumption and these three powers.

## What about the full proposal?

We also integrated the
[full circular expression](return_calculation.md#how-the-work-enters) twice to
obtain its phase. If we temporarily allow impossible counts, we find a local fit
to GW170817 with a score of **33.28** and $\eta=0.322$. With equal counts a
nearby fit gives **28.81**. The fit varies the overall time scale in both cases.
Its first duration can differ from the estimate in the separate test.

These are numerical searches. The reason we can check **every** count ratio in
the [timing table](round_trip.md#how-close-does-it-come) is the
[slope calculation](return_calculation.md#what-if-the-counts-are-different),
which fixes the first duration and compares successive intervals directly.

## Predicting the two outer bands

For GW170817 we took the short fit from 25 to 400 Hz and kept **everything**
fixed. That includes when the signal should arrive and which way each detector
should be moving. We selected the outer bands for this test before measuring
their match to the prediction. This is an exploratory check in the same
recording.

For each band compare the recording with two patterns. The first is the
predicted signal. The second is the same pattern shifted by a quarter cycle. A
perfectly timed signal of the predicted size should give the first column and
zero in the last.

| Band left out | Expected along prediction | Measured along prediction | Measured a quarter cycle away |
| ------------- | ------------------------: | ------------------------: | ----------------------------: |
| 20 to 25 Hz   |                      3.80 |                      2.86 |                         −4.30 |
| 400 to 800 Hz |                      4.86 |                      3.12 |                         +3.72 |

The third reading is large in both bands. An error in the overall strength alone
would change the middle column and leave the last one at zero in the absence of
noise. Freeing all three phase coefficients in the middle band also leaves
appreciable values in the last column, −3.08 and +4.16.

To calculate the table let $h$ be the predicted transform, $d$ the recording and
$S$ the estimated noise spectrum. Sum over both detectors and the frequencies in
the band. Then

$$
a^2=4\Delta f\sum\frac{|h|^2}{S},\qquad
z=\frac{4\Delta f}{a}\sum\frac{h^*d}{S}.
$$

The three columns are $a$, $\operatorname{Re} z$ and $\operatorname{Im} z$. We
used $|z-a|^2$ to measure the miss in each band. The sum for the two bands is
**36.29**. We chose this summary of the errors after seeing the components.

## How much can noise do?

We made a signal with the short equation at the fitted parameters and added it
to each of six earlier 256-second records. We refitted the middle band each
time, starting near the injected parameters. This tests how errors in estimating
the counts and detector offsets affect the predictions as well as what the noise
in the two outer bands does.

| Test                              | Trials | Largest combined miss | At least as large as the event |
| --------------------------------- | -----: | --------------------: | -----------------------------: |
| Four starting phases per record   |     24 |                 14.05 |                              0 |
| Sixteen starting times per record |     96 |                 36.59 |                              1 |

The second test was a follow-up to the first. We moved the signal earlier by
five seconds at a time. The two tests share one placement in each record. The
trials reuse noise, and we have no independent sample of 120 events. Neither row
supplies a significance level.

Changing the length of the noise estimates from 32 seconds to 16 or 64 gave a
combined miss of 36.47 or 41.85. Starting our record 5 to 25 seconds later gave
36.30 to 37.05. Cutting an additional 0.7 seconds around the
[Livingston disturbance](four_doublings.md#could-the-method-be-giving-us-the-reversal)
gave 29.24.

Finally we let the fit see **all** the frequencies from 20 to 800 Hz. We get
$\eta=0.1833$ and a score of 33.95, close to 33.99 with three free coefficients.
A fresh fit can absorb some of the discrepancy. It no longer predicts the outer
bands in advance.

The predictions are sensitive to small phase errors accumulated over many
cycles. They also assume an amplitude law, a fixed orientation, constant
propagation and a slowly shrinking circular orbit. We have ignored spin, tides
and calibration uncertainty. We would keep the short expression as an
approximation and avoid using it to infer individual Entity counts.

[Check the calculations](../checks/returns.md) ·
[Data and sources](../verification.md#comparing-earlier-turns)
