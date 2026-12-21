# Timing the two doublings

> **[Traditional physics and experiments](../README.md)** · The calculation
> converts orbital evolution into a predicted sweep in signal frequency.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[What happened](two_doublings.md) · [What the loss must do](sideways_loss.md) ·
[Code and results](../checks/GW170817.md)

We try to give the [proposed step](shape_rule.md#one-proposed-step) every
advantage. Choose the two counts and the units. Require only that the signal
take the observed time to rise from 25 to 50 cycles per second. How long can it
take to go from 50 to 100?

## Circular orbits

Use the smooth limit of the two terms, keeping them unchanged as the pair
spirals in. This is a stronger hypothesis than using each for its leading
effect. Take the orbit to be nearly circular and the inward drift slow enough to
use successive circular orbits. Ignore the spins and internal motions of the two
groups. Let

$$
M=(N_A+N_B)\frac{U}{h},\qquad
\eta=\frac{N_A N_B}{(N_A+N_B)^2},\qquad
\mathcal T=M\tau .
$$

Here $U$ is the original ruler, $h$ is the gap on the time ruler and $\tau$ is
the duration of a tick in seconds. We can include a common constant stretching
of the recorded signal in $\mathcal T$. Take $r$ in gaps, sideways speed $v$ in
gaps per tick and $u=M/r$. Let $L=rv$ measure the area swept out per tick,
counting the triangle twice.

The proposed inward pull gives $v^2=u(1+3v^2)$. The squared projections of the
line between the stars repeat twice per turn. Suppose the signal we receive
follows this pattern without a frequency-dependent delay. Its frequency $f$ in
cycles per second satisfies

$$
v^2=\frac{u}{1-3u},\qquad
\frac{L}{M}=\frac{1}{\sqrt{u(1-3u)}},\qquad
\pi\mathcal T f=\frac{u^{3/2}}{\sqrt{1-3u}} .
$$

Use the branch $0<u<1/6$, where smaller orbits require less $L$. A small radial
displacement at fixed $L$ oscillates on this branch. In fact the slope of the
net outward acceleration $L^2/r^3-M/r^2-3ML^2/r^4$ at equilibrium is
$-(M/r^3)(1-6u)/(1-3u)$.

## The change in frequency

Only the sideways term changes $L$. Use the
[change along the previous step](shape_rule.md#three-releases), divide it by $v$
and convert to seconds. With dots denoting derivatives in seconds,

$$
\frac{\dot L}{L}
=\frac{16\eta}{5\mathcal T}u^3(u-3v^2)
=-\frac{32\eta}{5\mathcal T}u^4\frac{1+3u/2}{1-3u}.
$$

Differentiate $L$ above and equate the two expressions. This gives

$$
\dot u=\frac{64\eta}{5\mathcal T}u^5\frac{1+3u/2}{1-6u}.
$$

Put $y=(\pi\mathcal T f)^{2/3}=u/(1-3u)^{1/3}$. Using
$d\log f/du=3(1-2u)/(2u(1-3u))$, we obtain

$$
\boxed{\frac{dt}{df}=
\frac{5f^{-11/3}}{96\pi^{8/3}\eta\mathcal T^{5/3}} H(u)},
\qquad
H(u)=\frac{1-6u}{(1+3u/2)(1-2u)(1-3u)^{1/3}}.
$$

The leading approximation sets $H=1$. Our step gives $H=1-9u/2+O(u^2)$. The
negative sign matters.

## Why equal counts give the longest time

Write $D_1$ and $D_2$ for the integrals of $dt/df$ over 25 to 50 and 50 to 100
Hz. Change the variable of integration in the second integral from $f$ to $f/2$.
Then

$$
R=2^{8/3}\frac{D_2}{D_1}
=\frac{\int_{25}^{50} f^{-11/3} H(u(2f))\,df}
{\int_{25}^{50} f^{-11/3} H(u(f))\,df}.
$$

For $H=1$ the ratio is one. For the proposed step $H$ decreases, so $R<1$. This
test alone requires neither a count nor a scale.

We can do better. Increasing $\mathcal T$ reduces $H$ by a larger fraction at
every frequency in the second interval than at any lower frequency in the first.
To see this, the fractional rate of decrease with respect to $\mathcal T$ at
fixed $f$ is the same as that with respect to $f$ at fixed $\mathcal T$,

$$
-\frac{d\log H}{d\log f}
=\frac{2u(1-3u)}{3(1-2u)}
\left[\frac{6}{1-6u}+\frac{3}{2+3u}
-\frac{2}{1-2u}-\frac{1}{1-3u}\right].
$$

Both factors are positive and increasing. The derivative of the first has the
sign of $1-6u+6u^2$. The bracket starts at $9/2$. In its derivative,
$36/(1-6u)^2-4/(1-2u)^2$ is at least 32. The other two terms together subtract
at most $9/4+12$. Thus $R$ decreases with $\mathcal T$.

At fixed $\eta$, $D_1$ decreases with $\mathcal T$. At fixed $\mathcal T$, $D_1$
is proportional to $1/\eta$. To keep $D_1$ unchanged when $\eta$ falls, we must
increase $\mathcal T$. That lowers $R$ and therefore $D_2$.

Since $(N_A-N_B)^2\ge0$, $\eta\le1/4$. **Equal counts give the upper bound.**
For counts so unequal that the stable branch ends before 100 Hz, this model
doesn't describe two complete doublings.

## Getting the times from the recordings

We used the [cleaned GW170817 strain](https://gwosc.org/events/GW170817/) from
Hanford and Livingston. We used neither a published mass estimate nor a value of
$G$. A signal with an increasing frequency spends more time near some
frequencies than others. In the stationary phase approximation, the time at
which it passes frequency $f$ is the slope of its Fourier phase divided by
$2\pi$, up to a sign and a choice of time origin.

Use the Fourier convention $e^{-2\pi i f t}$ and write a trial transform in
detector $d$ as

$$
C_d f^{-7/6}\exp[-i(\Psi(f)+2\pi f t_d)] .
$$

The complex amplitude $C_d$ and arrival offset $t_d$ are free in each detector.
With this choice of sign, $\Psi''(f)=2\pi\,dt/df$. In the leading approximation
an amplitude proportional to $v^2$ gives $f^{2/3}$, and the stationary phase
factor $\sqrt{dt/df}$ contributes $f^{-11/6}$. We also tried other amplitudes.

Set $f_0=50$ Hz, $q=f/f_0$. Fit a smooth phase with two adjustable numbers,

$$
\Psi=Aq^{-5/3}+B\left(q^{-1}-\frac9{20}q^{-5/3}\right).
$$

Differentiating twice gives

$$
\frac{dt}{dq}=\frac{40/9}{2\pi f_0}\,q^{-11/3} K(q),\qquad
K(q)=A+\frac9{20}B(q^{2/3}-1).
$$

Thus $A$ measures the local scale at 50 Hz. Either sign of the trend is allowed.
These two fitted numbers describe the recording. They enter no proposed physical
Rule.

For comparison the circular Rule gives

$$
K(q)=\frac{3H(u(f))}{128\eta\,y_0^{5/2}},
\qquad y_0=y(u(50)),\qquad y(u(f))=y_0 q^{2/3}.
$$

Here $f=q f_0$. The calculation solves for $u$ at 50 Hz by requiring the
integral over the first doubling to match the fit. It then computes the second
integral without another adjustment.

| Calculation                                   | $D_1$ in seconds | $D_2$ in seconds |     $R$ |
| --------------------------------------------- | ---------------: | ---------------: | ------: |
| Two powers, both detectors                    |          76.9641 |          12.1662 | 1.00372 |
| Allow another power, $q^{-2/3}$, in the phase |          76.9109 |          12.1611 | 1.00400 |
| Leading approximation                         |          76.9641 |          12.1211 |       1 |
| Proposed Rule, equal counts                   |          76.9641 |          11.7168 | 0.96665 |
| Proposed Rule, $\eta=0.18$                    |          76.9641 |          11.6581 | 0.96180 |

In the first row $A=2717.66$ and $B=51.08$. In the equal-count row,
$u(50)=0.0158061$. The rows with a specified Rule use the first row's $D_1$. The
digits show differences between calculations.

## Checks on the fit

- We estimated the noise separately at each detector. We maximized the sum of
  squared noise-weighted correlations, normalized by the squared norm of each
  trial signal. The fit used $25\le f<100$ Hz. We searched both signs of $B$ and
  all time offsets modulo the 128-second record, then refined the best
  candidates. The individual detector fits start at the joint solution.
- Changing the noise segments from 32 seconds to 16 or 64 seconds, masking
  frequencies within 2 Hz of 60, cutting off the last 1.5 seconds before the
  reference time, and changing the amplitude to a constant or $f^{-3/2}$ all
  give $D_2$ between 12.163 and 12.167 seconds.
- We also fitted the circular Rule **directly**. We integrated its phase
  curvature twice and searched over scales and count ratios, allowing both times
  to change freely. The best combined correlation score we found was 16.16
  against 25.68 for the two powers with the same amplitude prescription. This
  was a finite search. We have no proof of a global optimum.
- We integrated the full smooth step in polar coordinates without imposing
  circular motion as the pair evolved. For equal counts, starting on a slowly
  shrinking orbit at 22.5 Hz, both intervals agreed with the circular result
  within seven millionths of a second. We repeated the integration at a tighter
  tolerance and also tried $\eta=0.18$. This checks slow drift in these cases.
  It says nothing about large eccentricity or long-term rounding of discrete
  steps.

## Three short pieces

As a check on fitting one curve, we picked three separate bands after the main
fit. In each, fit only a multiple of $f^{-5/3}$, an independent phase and a
time. Allow the multiple to change from band to band. The slope at the center
gives the passage time relative to the chosen origin.

| Band in Hz       | Center | Livingston time in seconds | Hanford time in seconds |
| ---------------- | -----: | -------------------------: | ----------------------: |
| 31.5 to 40.5     |     36 |                  $-34.597$ |               $-61.506$ |
| 47.25 to 60.75   |     54 |                  $-11.725$ |               $-11.738$ |
| 70.875 to 91.125 |     81 |                   $-3.955$ |                $-3.952$ |

The first Hanford maximum jumps by tens of seconds when we narrow the band. We
cannot identify that weak piece reliably on its own. Livingston gives 22.872
seconds and then 7.770 seconds for two successive increases by a factor of 1.5.
The same bound with 1.5 in place of 2 gives **at most 7.592 seconds**. Changing
the fractional half-width from 12.5% to 10.5% or 15% leaves the second interval
between 7.767 and 7.778 seconds in Livingston.

## Can the fit recover a signal from the proposed Rule?

We used the numerical orbit with equal counts to make a signal proportional to
$v^2\cos(2\phi)$, where $\phi$ is the orbital angle. We also made signals with
the fitted phase and with only the leading power. All three have the same
nominal signal-to-noise ratios as the event at the two detectors, rounded to
11.55 and 22.93. For each signal we repeated the search from the beginning in
twelve earlier, non-overlapping stretches of the two recordings.

| Input signal    | Range of recovered $D_2$ in seconds | Range of recovered $R$ |
| --------------- | ----------------------------------: | ---------------------: |
| Numerical orbit |                  11.7137 to 11.7214 |     0.96617 to 0.96744 |
| Leading power   |                  12.1181 to 12.1238 |     0.99963 to 1.00056 |
| Fitted phase    |                  12.1632 to 12.1685 |     1.00328 to 1.00405 |

The noise estimates are shared within each group of six trials. These are checks
on recovery. The ranges are not confidence intervals. We have not estimated a
false-alarm probability, marginalized over calibration errors or compared all
possible sources of phase shifts. The
[published tests](https://arxiv.org/pdf/1811.00364#page=2) vary individual
corrections to a different waveform. The table is our own analysis.

## Reproducing the calculation

Use the [analysis code](../checks/GW170817.md) with NumPy, SciPy and h5py. In
the working directory put the two 4096 Hz files from the
[GWOSC data release](https://doi.org/10.7935/K5B8566F),
[Hanford](https://dcc.ligo.org/public/0146/P1700349/001/H-H1_LOSC_CLN_4_V1-1187007040-2048.hdf5)
and
[Livingston](https://dcc.ligo.org/public/0146/P1700349/001/L-L1_LOSC_CLN_4_V1-1187007040-2048.hdf5).
The code checks both files by SHA-256. The cleaned release has the short
Livingston disturbance removed.

Time in each file starts at GPS 1187007040. We filtered the full files in both
directions with a sixth-order 15 Hz high-pass Butterworth filter. We estimated
the noise by median Welch spectra on seconds 64 to 1620, using Hann windows with
50% overlap. The event record starts at second 1722, lasts 128 seconds and
tapers over four seconds at either end. The reference time is second 1842.43. In
the recovery tests we used seconds 64 to 1600 in twelve blocks, estimating noise
from the opposite half of those blocks each time.

This work uses data from the Gravitational Wave Open Science Center, provided by
the LIGO Scientific Collaboration and the Virgo Collaboration.

[Source checks](../verification.md#timing-the-two-doublings)
