# Can we take one ruler from the early universe to the nearby stars?

> **[Traditional physics and experiments](../README.md)** · This compares
> distances through a physical model of an early ruler and its observational
> calibration.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

[The expansion test](expansion.md) ·
[Microwave background and galaxy distances](../checks/distances.md) ·
[Supernovae](../checks/supernovae.md)

We got a good fit to the galaxy distances by adjusting how long we made the
acoustic ruler. Now take that freedom away.

Start with observations of the microwave background. Use them to estimate the
contents and expansion of the universe in a particular model. Predict what the
galaxy survey should see. Then ask what the same model implies for distances to
exploding stars.

## What we borrow from Planck

We use the
[public Planck samples](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/)
for flat space with ordinary matter, cold dark matter, radiation, neutrinos and
a cosmological constant. They use microwave temperature, polarization and
lensing measurements. We selected the chains without supernova or acoustic
galaxy distances added.

The team already solved for the behavior of matter and radiation, the formation
of neutral atoms, the evolution of density fluctuations and the light received
from the early universe. Those calculations supply substantial physics beyond
our [gravity Rule](../field/ten_velocities.md). We are testing whether the
results carry over.

| Quantity                                 | Mean and standard deviation from the samples |
| ---------------------------------------- | -------------------------------------------: |
| Present matter fraction $\Omega_m$       |                          $0.31528\pm0.00733$ |
| Present expansion rate $H_0$ in km/s/Mpc |                               $67.36\pm0.54$ |
| Acoustic ruler $r_d$ in megaparsecs      |                              $147.09\pm0.26$ |
| Scale $c/(H_0r_d)$                       |                             $30.260\pm0.281$ |

These reproduce the corresponding
[Planck results](https://arxiv.org/abs/1807.06209) where tabulated. The matter
fraction includes more than atoms. For instance the densities of cold dark
matter and baryons in the same units are $0.11999\pm0.00118$ and
$0.02237\pm0.00015$. Their ratio is about **5.36**. The data used in this
inference give no prescription for placing that material around
[an individual galaxy](../galaxies/galaxies.md).

## A prediction with no fit to the galaxy distances

Take all four chains. For each of 25,225 weighted samples, form the entire
vector of thirteen [DESI distances](expansion.md#try-the-whole-distance-curve).
Keep each sample's own scale and matter fraction together. Their correlation is
**0.99925**. Changing one without the other gives combinations the microwave
observations hardly allow.

Let $\mu$ be the predicted mean vector, $P$ its covariance, $y$ the observed
vector and $C$ the survey covariance. Treat the measurement errors from the two
sources as independent. Use

$$
Q=(y-\mu)^{\mathsf T}(P+C)^{-1}(y-\mu).
$$

This gives **15.92 for thirteen measurements**. To check what this means, draw a
Planck sample, add simulated DESI noise to its predictions and calculate $Q$ for
that new set of distances. In 250,000 trials, 63,367 had at least this much
discrepancy. The four chains separately gave $Q$ from 15.57 to 16.13 on the
actual data. Adding a small radiation contribution in the late distance integral
gives 15.84.

If we treated the prediction as known exactly and used just $C$, we would get
30.38. The uncertainty from the first experiment matters.

There is also a shift worth taking seriously. Weight each Planck sample by how
well it predicts DESI. The matter fraction moves to $0.3009\pm0.0038$, $H_0$ to
$68.42\pm0.31$ and $r_d$ to $147.52\pm0.20$. These are now joint estimates. A
reasonable overall score can coexist with a preference for a shift along a
particular direction.

## Does the shape work for supernovae?

A standardized Type Ia supernova supplies a brightness comparison. For a
transparent path with photon number conserved and the same light Rule, the
luminosity distance of a comoving source is $D_L=(1+z)D_M$. The photons arrive
with less energy, and pulses emitted in succession arrive farther apart. Each
effect gives one factor $1+z$ in the denominator of the received power. The area
gives $4\pi D_M^2$. This is a statement about emitted and received signals.

Write $m$ for corrected apparent magnitude and $M$ here for absolute magnitude.
With distance in megaparsecs,

$$
m=M+25+5\log_{10}D_L.
$$

Fit a free common offset to each catalog. This absorbs the absolute brightness
and the overall distance scale. We can still infer the matter fraction from the
**shape** of the curve. The calculation uses the appropriate heliocentric and
corrected redshifts for the two factors in the distance formula.

| Sample                                          |         Entries we used | Matter fraction from the shape | Extra squared error using 0.3009 |
| ----------------------------------------------- | ----------------------: | -----------------------------: | -------------------------------: |
| [Pantheon+](https://arxiv.org/abs/2202.04077)   |      1,590 light curves |      $0.332^{+0.018}_{-0.018}$ |                             2.97 |
| [Union3](https://arxiv.org/abs/2311.12098)      | 22 compressed distances |      $0.356^{+0.028}_{-0.026}$ |                             4.54 |
| [DES-Dovekie](https://arxiv.org/abs/2511.07517) |        1,820 supernovae |      $0.330^{+0.015}_{-0.015}$ |                             3.89 |

These samples overlap. We take each in turn. All three favor more matter in this
model than the galaxy distances alone did. As a check, the respective papers
give 0.334, 0.356 and 0.330. Our Pantheon+ result differs by about 0.002. We
report our fit to the public files. We haven't accounted for every difference
from the original analyses.

[DESI](https://arxiv.org/abs/2503.14738) also fit a time-dependent ratio of
pressure to energy density. The reported preferences over a constant vacuum term
with microwave data and Pantheon+, Union3 or the original DES five-year analysis
were respectively 2.8, 3.8 and 4.2 standard deviations. Their microwave data,
fits and comparison statistic differ from ours. DES-Dovekie is a later
recalibration. Our table doesn't measure those preferences.

## Use the stars to set the scale

Some supernova hosts have distance estimates from Cepheid variables. Use those
to determine the absolute brightness. Use one catalog, Pantheon+, and its full
covariance. The selection now gives 1,657 light curves including 77 calibrator
entries. For those entries use the host distances directly. Use the model
distances for the others. Fit $M$, $H_0$ and $\Omega_m$.

We get $H_0=73.53$ km/s/Mpc, with an interval of **72.52 to 74.56** when we
increase the minimum squared error by one and refit the other two parameters.
The [Pantheon+ analysis](https://arxiv.org/abs/2202.04077) reports $73.6\pm1.1$.
The [SH0ES baseline](https://arxiv.org/abs/2112.04510) of $73.04\pm1.04$ uses a
different selection and analysis.

Compare this calibration with the microwave and galaxy prediction **before** any
supernova updates. Use the matter fraction of each sample when fitting the
brightness. At the joint mean fraction of 0.3009 the stellar result is 73.78.
The difference in the fitted distance normalizations, expressed in magnitudes,
is

$$
\Delta=0.1636,\qquad
s_\Delta=\sqrt{0.02975^2+0.00882^2}\simeq0.0310.
$$

The first uncertainty comes from the calibrated supernova fit at fixed matter
fraction. The second comes from the variation of the difference over the joint
samples. The difference is **5.27 combined standard errors** under these
assumptions. The same calculation against Planck alone gives 5.79. The numbers
depend on treating the supplied errors as adequate and the external measurements
as independent.

This is the Hubble tension in this calculation. We can't call the model with
these inputs a success on all the observations.

## What changes when we use other stars?

[Dhawan and colleagues](https://arxiv.org/abs/2612.05932) used the tip of the
red giant branch from [Jang and colleagues](https://arxiv.org/abs/2612.05933)
and a separately analyzed supernova sample. The combined analysis reports 68.65,
with a statistical uncertainty of 0.98, supernova systematics of 1.21 and
red-giant systematics of 1.2 in the same units. That value is quite compatible
with 68.42. More than one part of the analysis changed. These numbers alone
don't tell us which calibration is right.

We can ask a sharper question. Keep the Cepheid distances, keep the sound ruler,
keep the way light travels and change **the entire late expansion history**. How
much freedom does that buy us?

[An upper bound from the order of distances](distance_bound.md) ·
[Code and data](../checks/supernovae.md) · [Source record](../verification.md)
