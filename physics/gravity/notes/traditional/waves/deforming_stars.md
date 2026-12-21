# What if the two stars change shape?

> **[Traditional physics and experiments](../README.md)** · Deformation and
> phase shifts are modeled from binary dynamics and detector data.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[Comparison Rule](../field/falling_probes.md) ·
[Earlier attempt](../early_orbits/round_trip.md) ·
[Code, data and checks](../checks/tides.md)

An orbit changes the picture of two stars even if each star is a point. A real
star is a Collection. The side nearer its companion is pulled harder than the
side farther away. The star itself can change shape. The closer the pair come,
the larger that effect should be.

In GW170817 we have two recordings of the **same pair**. Could we use one to
learn something about the stars that helps predict the other?

## What we can borrow from the common Rule

The [smooth equations](../field/ten_velocities.md) are Einstein's. That gives us
a well-studied calculation for two bodies slowly spiraling together. We can use
it to go beyond the
[short equation](../early_orbits/round_trip.md#what-the-equation-says). We
borrow the radiation law from that calculation.

Let $\mathcal T$ be the total source strength in light seconds as inferred at
the detector. A constant stretch of the received signal is included. Let
$\eta=X(1-X)$ where $X$ is one star's fraction of the total inertia. Write
$y=(\pi\mathcal T f)^{2/3}$. In the ratio of time spent per unit frequency to
the leading prediction, we have

$$
\begin{aligned}
\text{earlier short equation}&\quad 1+3y-4\pi y^{3/2},\\
\text{common Rule}&\quad 1+
\left(\frac{743}{336}+\frac{11}{4}\eta\right)y
-4\pi y^{3/2}+O(y^2).
\end{aligned}
$$

For example, differentiate the frequency-domain phase in
[Buonanno and colleagues](https://arxiv.org/abs/0907.0700) twice. The leading
term goes as $f^{-5/3}$. The next two go as $f^{-1}$ and $f^{-2/3}$. Their
coefficients relative to the leading one acquire factors $9/20$ and $1/4$
respectively.

Both calculations contain $4\pi$. They give different explanations of it. The
second coefficient of $y$ can be **at most 2.899**. Even an exactly equal pair
can't make it three.

## Can we tell those apart?

Use both cleaned detectors for GW170817 and Livingston for GW190425. Fit 25 to
400 Hz, allowing a separate time, phase and amplitude for each detector. The
score is the noise-weighted strength of the matched signal. Take the full
nonspinning point-body phase through order $y^{7/2}$ relative to its leading
term, called TaylorF2 at 3.5 post-Newtonian order.

| Event    | Short equation score | Point-body score | Short $\eta$ | Point-body $\eta$ |
| -------- | -------------------: | ---------------: | -----------: | ----------------: |
| GW170817 |               33.288 |           33.290 |        0.190 |             0.249 |
| GW190425 |               11.852 |           11.846 |        0.191 |             0.249 |

There is very little to choose between these scores. But the corresponding
inertia ratios are about **two to one** and **nearly equal**. The ratio is far
less certain than one would think by looking at the agreement of the two
short-equation estimates alone. Inferring actual Entity counts would require an
additional link from inertia to count.

Now keep the point-body fit to GW170817 fixed and
[predict the two omitted bands](../early_orbits/predicting_the_signal.md). The
last column measures the component a quarter cycle out of step, in the same
noise units.

| Frequencies   | Expected | Measured along prediction | Out of step |
| ------------- | -------: | ------------------------: | ----------: |
| 20 to 25 Hz   |     3.80 |                      4.70 |     $-2.84$ |
| 400 to 800 Hz |     4.86 |                      2.51 |     $+4.13$ |

The sum of the squared misses in both columns is 31.47. None of the 96
[repeated trials](../checks/tides.md#refit-simulated-signals-in-the-earlier-records)
with that middle fit placed in earlier detector noise reached this value. The
analogous sum for the short equation was 36.29. Neither point forecast is
satisfactory here.

## Let the stars deform

Take the two leading symmetric tidal terms from
[Wade and colleagues](https://arxiv.org/abs/1402.5156). In the phase convention
used in the code they add

$$
\delta\Psi=-\frac{3\widetilde\Lambda}{128\eta\, y^{5/2}}
\left(\frac{39}{2}y^5+\frac{3115}{64}y^6\right).
$$

$\widetilde\Lambda$ describes how readily the stars deform. It depends on their
internal structures. We neglect a term involving their difference and take both
spins to be zero. Keeping the point-body terms through $y^{7/2}$ leaves higher
powers uncalculated even before the first tidal term. A fitted deformation could
absorb some missing physics.

If we allow a nonnegative deformation and fit only 25 to 400 Hz, the local fit
still picks **zero**. We can't predict the deformation from that fit. Here's a
different test.

1. Use Hanford from 20 to 800 Hz to estimate the deformation.
2. Take only that number to Livingston. Fit the scale, inertia ratio, time,
   amplitude and phase there using 25 to 400 Hz. Predict the omitted bands.
3. Repeat with zero deformation. Compare the two forecasts on the same omitted
   frequency bins.
4. Reverse the roles of the detectors.

The gain below is the reduction in half the noise-weighted squared error, or the
difference of log likelihoods in a fixed Gaussian noise model. Positive values
favor the deformation learned from the other detector.

| Learn from | Test on    | Fitted $\widetilde\Lambda$ | Gain at 20–25 Hz | Gain at 400–800 Hz |
| ---------- | ---------- | -------------------------: | ---------------: | -----------------: |
| Hanford    | Livingston |                        583 |          $+0.13$ |            $+7.27$ |
| Livingston | Hanford    |                        708 |          $-0.11$ |            $+3.56$ |

**It helps at the high end in both directions.** It does almost nothing for the
low end. These are exploratory tests. The omitted bands were already known to
us, and the two directions use the same data in different roles.

## How much confidence should we put in that?

We added simulated signals to six earlier 256-second records, shifting each
record 16 ways. We repeated both fits in both directions each time. The observed
total gain was 10.85.

| What we put in the earlier noise    | Trials with at least this gain | Distinct noise records contributing |
| ----------------------------------- | -----------------------------: | ----------------------------------: |
| Best joint 20–800 Hz point-body fit |                        1 of 96 |                              1 of 6 |
| Best joint 20–800 Hz deformable fit |                        9 of 96 |                              5 of 6 |

The sign of the gain also survived changes to the fitting band, noise estimates,
window positions and removal of a brief stretch around the Livingston
disturbance. The fitted deformation is sensitive to those choices. For example,
changing the noise estimation interval from 32 to 64 seconds moves the Hanford
estimate from 583 to 395.

There is an important countercheck. Fit both detectors jointly over **all** the
frequencies. With zero deformation we get 34.0375. With deformation free we get
34.0827 at $\widetilde\Lambda\simeq670$. The corresponding gain is only
**1.54**, half the difference of the squared scores. The larger gain above
partly reflects the difficulty of extrapolating the middle fits. It is not a
detection significance. The trials also reuse noise, and the event itself
determined both injected signals.

The deformation gives a plausible contribution in the right direction. It does
not settle how gravity acts on the constituents of a star, supply their internal
response, or rescue the
[failed full comparison with earlier turns](../early_orbits/return_calculation.md).

[Reproduction](../checks/tides.md) · [Source record](../verification.md) ·
[What happens when two black holes merge?](merger_and_speed.md)
