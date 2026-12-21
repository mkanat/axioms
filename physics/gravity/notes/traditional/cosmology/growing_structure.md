# Can the same pull grow the structures we see?

> **[Traditional physics and experiments](../README.md)** · The calculation
> needs initial conditions, expansion and a law for the growth of perturbations.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

The [comparison of light and motion](light_and_motion.md) allows the overall
amount of clumping to cancel. Now keep it. Start with the small fluctuations
inferred from the microwave background. Use them to predict galaxy motions much
later and the bending of light by the accumulated matter.

Two observations stand out. **Some quasar analyses give more motion than
predicted. Nearby lensing and clustering give less clumping.** Simply
strengthening every pull would move one of these results the wrong way.

This is a test of a specific completion of the smooth Rule. We take a spatially
flat universe, ordinary matter, cold unseen matter, radiation, neutrinos and a
constant background term. The matter content, initial fluctuations and scale
come from fitting the early data with this model. The space and time axioms
supply none of those numbers.

## First try the change in motion

Call the amplitude of the density pattern $D(a)$ and put $f=d\ln D/d\ln a$. On
large scales where pressure and radiation make little difference the
[proposed focusing law](../field/falling_probes.md) and conservation give

$$
\ddot D+2H\dot D=\frac{3H_0^2\Omega_m}{2a^3}D.
$$

Here the dot counts changes per common reference interval, $a$ measures
expansion, $H=\dot a/a$ and $\Omega_m$ is today's matter fraction. The term on
the right makes matter flow toward an excess of matter.

Take the same four measurements from [SDSS](https://arxiv.org/abs/2007.08991) as
in the [test of coasting](lasting_pull.md). Give each model one unknown initial
amplitude. Coasting would keep $p$ constant. The growing solution requires
$p\propto a^2 H D f$. Using exactly the same distance and motion errors, the
minimum squared discrepancy drops from **16.52 to 1.83** at $\Omega_m=0.3153$.
Using the [distance-only fit](expansion.md#try-the-whole-distance-curve) of
0.2975 gives 1.74. We have not used the amount of clumping inferred from early
radiation yet.

There is a second prediction. With equal potentials, the gravitational
constraint and $\theta=f\delta$ give $E_G=\Omega_m/f$. A reference matter
fraction of 0.3153 gives 0.414 at redshift 0.50. The three
[galaxy lensing estimates](https://arxiv.org/abs/2507.16098) there are
$0.335\pm0.068$, $0.253\pm0.055$ and $0.381\pm0.070$. The middle one is the
largest disagreement among the eighteen DESI comparisons. For those same three
surveys the authors' own six-bin scores are 4.4, 10.8 and 1.4, using their
theoretical curve, which differs slightly from our growing solution. With
microwave background lensing, [ACT and Planck](https://arxiv.org/abs/2405.12795)
find $0.34\pm0.05$ at 0.555 and $0.43^{+0.11}_{-0.09}$ at 0.316. We expect about
0.405 and 0.456, respectively.

## Put back the initial amplitude

Normalize $D(1)=1$ and predict the motion $B=fD\sigma_8(1)$ using the present
fluctuation amplitude implied by the early measurements. For this comparison we
use 25,225 weighted [Planck samples](https://arxiv.org/abs/1807.06209) and a
[linear transfer calculation](../checks/growth.md#transfer-calculation) with
radiation and neutrinos. We use the published survey measurements, including
their correlations. The forecast uses none of these low-redshift velocity
measurements.

| Sample   | Redshift | Motion from the early data | Measured motion |
| -------- | -------: | -------------------------: | --------------: |
| Galaxies |    0.380 |                      0.477 | $0.497\pm0.045$ |
| Galaxies |    0.510 |                      0.475 | $0.459\pm0.038$ |
| Galaxies |    0.698 |                      0.463 | $0.473\pm0.044$ |
| Quasars  |    1.480 |                      0.378 | $0.462\pm0.045$ |

The quasar result looks about 1.9 standard deviations high. But we also have two
distances from the same maps. We can ask a more precise question.

**Given the two measured distances, how much motion should the same analysis
report?**

The errors in the reported motion are correlated by $+0.636$ with the transverse
distance errors and $-0.347$ with the radial ones. A high radial distance tends
to go with a low motion estimate. The measured radial distance is slightly high.
That shifts our forecast down and narrows its range.

![Joint forecast for the part of the motion error inferred from the distances and the measured motion. The quasar measurement lies above the joint prediction.](../../figures/quasar_motion.svg)

_Figure 1._ The horizontal coordinate compresses the two measured distances into
the shift they imply for the motion forecast. The shaded ellipses enclose 68%
and 95% of the joint Gaussian approximation. The vertical segment gives one
conditional standard deviation at the observed shift. The forecast concerns what
the survey would report, including correlated errors.

In the [combined quasar analysis](https://arxiv.org/abs/2007.08998) alone this
gives **$0.3655\pm0.0308$**, a difference of 3.13 standard deviations. The four
separate early-data chains give 3.12 to 3.14. For all four SDSS motion
measurements together, conditioning on the eight distances gives a squared
discrepancy of 11.84. About 1.81% of 200,000 conditional simulations give at
least that much. For all twelve measurements without conditioning the Gaussian
tail is about 22%. The distances themselves agree well. These are different
questions about the same data.

## How robust is the quasar discrepancy?

- The earlier overlapping [DR12](https://arxiv.org/abs/1607.03155) sample
  contains galaxies at 0.38, 0.51 and 0.61. The same conditional test gives a
  tail of about 41%.
- Replacing the radial distance by the alternative expansion-rate measurement
  and covariance in Hou and colleagues' appendix gives 3.13 standard deviations.
  Updating the early prediction with [DESI DR2 distances](two_distances.md)
  gives 2.86 with the original variables.
- The [two analyses of the eBOSS quasars](https://arxiv.org/abs/2007.08999)
  report $0.439\pm0.048$ from pairs at given separations and $0.476\pm0.047$
  from Fourier modes. Using only the first with its distances and covariance
  gives 1.31 standard deviations. A different
  [fit of the power spectrum](https://arxiv.org/abs/2210.17044) gives
  $0.437^{+0.036}_{-0.038}$. A
  [redshift-weighted analysis](https://arxiv.org/abs/2606.28790) finds its two
  weighting methods consistent under this cosmology.
- [DESI](https://arxiv.org/abs/2411.12021) uses a different smoothing
  convention. At the team's stated template its quasar estimate at 1.491 is
  0.435 against 0.375. Conditioning on its reported distances gives 1.99
  standard deviations. Conditioning on shape as well gives 1.74. With the
  acoustic measurements included, those numbers become 2.03 and 1.77.

The most discrepant subsample was identified by looking through the data. An
individual conditional discrepancy is not a discovery significance. The methods
reuse observations, and the compressed measurements and covariances can be
sensitive to modeling choices. We keep the quasar result as an unresolved check.

## How clumpy is the nearby universe?

The [Dark Energy Survey](https://arxiv.org/abs/2601.14559) compares distortions
of background galaxies, the positions of foreground galaxies and the correlation
between the two. One well measured combination is
$S_8=\sigma_8(1)\sqrt{\Omega_m/0.3}$. We read the public samples for the
following comparisons.

| Inputs                                             | Mean $S_8$ | Standard deviation |
| -------------------------------------------------- | ---------: | -----------------: |
| DES Year 6, linear galaxy bias                     |     0.7893 |             0.0120 |
| DES Year 6, nonlinear galaxy bias                  |     0.7888 |             0.0112 |
| DES Year 6, fixed neutrino mass                    |     0.7957 |             0.0116 |
| Primary radiation from Planck, ACT and SPT         |     0.8357 |             0.0125 |
| Planck including lensing, fixed neutrino mass      |     0.8315 |             0.0128 |
| Same Planck sample updated with DESI DR2 distances |     0.8086 |             0.0084 |

Compare independent draws from the DES linear analysis and the combined primary
radiation analysis. Only 0.39% of the weighted pairs have a lower value from
radiation. That separation corresponds to about 2.66 standard deviations in one
direction of parameter space. The authors report 2.6 in this comparison and 1.8
using all parameters.

The [acoustic distances](two_distances.md) favor a lower matter fraction.
Updating Planck with those distances moves the one-dimensional separation from
the main DES result from 2.40 to 1.33 standard deviations. Comparing with the
fixed-neutrino-mass DES analysis gives 2.07 and 0.91. The priors, sky data and
treatment of neutrinos matter to these comparisons. The same measurements supply
more than one row.

The relation between light and falling matter survives these checks. We still
lack an explanation of the inventory of matter and of why the early fluctuations
have the measured strength. We also have no evidence here that altering one
universal coefficient can resolve the differences.

[Checks and public data](../checks/growth.md) ·
[Sources](../verification.md#galaxy-motions-and-light)
