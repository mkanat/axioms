# How big a shadow should the star go around?

> **[Traditional physics and experiments](../README.md)** · The relation between
> an orbit and a shadow assumes a strong field model of light paths.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[The step comparison](../field/falling_probes.md) ·
[Orbit and light calculations](stellar_rays.md) ·
[Observations and reproducible fit](../checks/stellar.md)

A star called S0-2, also called S2, goes around the center of our galaxy in
about sixteen years. It comes close enough that we can watch its motion change
appreciably from one night to the next. What can the star tell us about a ray of
light passing hundreds of times closer to the center?

Use the
[observations archived at Caltech](https://authors.library.caltech.edu/records/sgk8r-c8d85)
through 2017. Put the rest aside. Fit the angular orbit on the sky and how fast
the star moves towards and away from us. Leave out the measured value of $G$,
the mass of the central object and the distance to it.

For the spherical [Rule for steps and light](../field/falling_probes.md), we get
a **shadow diameter of $50.89\pm0.82$ microarcseconds**. The uncertainty is from
this orbital fit. Spin, whatever produces the light in the image and the
measurement of the shadow are separate issues.

## Why the distance drops out

Call the semimajor axis of the orbit $a$ and the distance to the center $D$. Use
the source strength $M$ expressed as a length. The orbit gives us two numbers.

1. The angular semimajor axis $\alpha=a/D$. We can estimate it by watching where
   the star goes on the sky.
2. A speed scale $\beta=\sqrt{M/a}$, a fraction of the speed of light. We can
   estimate it from the shifting spectral lines, given the orbit's inclination
   and shape.

These come from one joint fit. In the nearly elliptical approximation
$\beta c=2\pi a/P$ where $P$ is the period. We get about 125.69 milliarcseconds
and 1,871 km/s. The star's actual speed changes greatly over the orbit.

Multiply the angle by the square of the speed fraction. The result is the angle
subtended by one unit of the source strength,

$$
\theta_g=\alpha\beta^2=\frac aD\frac Ma=\frac MD.
$$

We get about $4.90$ microarcseconds. A ray coming in from far away just escapes
capture at an apparent radius of $3\sqrt3$ times this angle. The
[light calculation](stellar_rays.md#the-capture-boundary) shows why. So the
predicted **diameter** is

$$
\boxed{d=6\sqrt3\,\alpha\beta^2.}
$$

The [Event Horizon Telescope analysis](https://arxiv.org/abs/2311.09484) reports
the following estimates in its Table 2. Take one column, the calibration from
simulations of magnetized gas.

| Image reconstruction | Inferred shadow diameter in microarcseconds |
| -------------------- | ------------------------------------------: |
| eht-imaging          |                        $48.9^{+5.2}_{-5.1}$ |
| SMILI                |                        $48.1^{+6.3}_{-5.2}$ |
| DIFMAP               |                        $46.9^{+4.9}_{-5.2}$ |

The paper's two other calibration methods give central estimates from 47.8 to
50.0. All use the same observing campaign. We don't average them. We used the
shadow estimates with a broad flat prior on diameter. Using a deviation already
measured relative to stellar orbits would put the stellar information into both
sides of our comparison.

A camera sees a bright ring of hot material. Finding the capture boundary from
it requires a model of that material and of the imaging process. Likewise the
central object may rotate. This is a useful check at the precision of the image.
It doesn't establish a spherical exterior to 0.82 microarcseconds or prove the
existence of a horizon.

## Open the 2018 envelope

We can now ask what happened to the light **from the star** as it went past the
center. In velocity units the leading prediction for the measured line shift is

$$
cz_{\mathrm{line}}\simeq v_{\parallel}
+\frac{v^2}{2c}+\frac{Mc}{r}+\text{offset}.
$$

$v_{\parallel}$ is positive for motion away from us. The two middle terms come
from how motion and the local comparisons affect an emitting mechanism. They add
about 200 km/s near closest approach. The calculation also has to allow for
where the star was when the light set out.

Let $s$ multiply the correction beyond the line-of-sight velocity. The proposed
Rule gives $s=1$. Try deleting the correction and halving it too. Refit the
original data under each hypothesis before forecasting.

| Correction | Discrepancy of the 19 new spectra | Increase in squared error when all 29 new readings are added |
| ---------- | --------------------------------: | -----------------------------------------------------------: |
| Full       |                             21.74 |                                                        28.76 |
| Half       |                             24.35 |                                                        35.42 |
| None       |                             45.35 |                                                        64.20 |

There were five new sky positions with two coordinates each. The first column of
results uses the covariance of the predicted spectra. The last compares the best
fits before and after adding the observations, keeping the error model fixed.
The expected sizes are roughly 19 and 29 respectively. Both statistics use the
same spectra. In 256 simulated repeats of the full Rule, 122 increases were at
least as large as 28.76.

**Drop the velocity-only calculation.** It has a large error even when we let
its fitted orbit change. Keeping half the correction survives this comparison.
The choice among those three calculations holds the dynamics and light
propagation fixed. It tests the spectroscopic part of the Rule.

## Use the positions to sharpen the prediction

Give the fit the five new sky positions. Keep the nineteen spectra hidden. With
the full Rule the predicted shadow diameter changes to $50.85\pm0.39$
microarcseconds. Repeating the fit with one of seven reference stars omitted at
a time gives a separate estimate of 0.14 microarcseconds for the reference frame
uncertainty.

![Differences between the 19 measured spectral shifts and the forecast. The velocity-only forecast misses the early data. The full forecast runs high late in the season.](../../figures/s2_spectra.svg)

Each dot is a measurement minus the full forecast. The bars are measurement
errors. The shaded band is one standard uncertainty in the predicted orbit at
each date. The brown line is the change when we refit and forecast with velocity
alone. The overall discrepancies for the full, half and missing corrections are
now **22.79, 30.12 and 58.24** for 19 readings.

The last nine points all lie below zero. One shared error in the orbit can do
this. Drawing from the predicted joint errors gives nine negative signs in about
29% of trials. If we use the first ten spectra too, the last nine are still low
by a fitted common offset of $41\pm18$ km/s. Their joint discrepancy is 10.7 for
nine readings. We noticed the pattern after seeing the plot. It is worth
recording, especially if more spectra are used.

## What can the star separate?

On a leading elliptical orbit $v^2/c^2=M(2/r-1/a)$. Hence

$$
\frac{v^2}{2c}=\frac{Mc}{r}-\frac{Mc}{2a}.
$$

The two proposed contributions vary in exactly the same way. A constant part
disappears into an unknown velocity offset. A model retaining only the motion
correction therefore looks like a half correction at this order. The star alone
is poor at telling us which contribution to credit. The
[comparison of supported atoms](solar_and_laboratory.md) changes the height
while keeping the motion the same.

As a check, fit the multiplier with all the data. We obtain $0.84\pm0.15$ with a
further 0.05 from the reference frames.
[Do and colleagues](https://arxiv.org/abs/1907.10731) reported a posterior
median 0.88, with uncertainties 0.16 and 0.047. We used a different orbit
calculation and error treatment. These are fits of the same observations.

The pre-2018 orbit also predicts a turn of about 11.6 arcminutes per revolution.
A [separate long observing program](https://arxiv.org/abs/2409.12261) fit the
multiplier of the predicted leading correction to the acceleration. It found
$0.918\pm0.128$ from S2 with a prior on the reference frame, $1.135\pm0.110$
from four stars and $1.016\pm0.226$ from S2 with only the interferometric sky
positions and radial velocities. The Rule predicts one. These are overlapping
checks.

Everything here uses the **strength of the central source measured by the
star**. The calculation tests whether the same strength works for very different
observations. It leaves
[how much strength a given amount of matter produces](../strength/source_strength.md)
open.

[Equations and assumptions](stellar_rays.md) ·
[Repeat the fits](../checks/stellar.md) ·
[Data and paper checks](../verification.md#the-star-and-the-shadow)
