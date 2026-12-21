# How much can changing the expansion history fix?

> **[Traditional physics and experiments](../README.md)** · The bound applies to
> a specified class of expansion histories and measured distances.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

[Why try this?](two_distances.md) ·
[Data and calculation](../checks/supernovae.md#bound-the-ruler-without-fitting-an-expansion-curve)

Imagine we change the pull of gravity at every epoch until we have an expansion
history we like. We still have to draw one distance curve through two kinds of
observations.

- A galaxy survey tells us a transverse distance in copies of the acoustic
  ruler.
- A supernova in a galaxy slightly farther away tells us a distance in
  megaparsecs, if we know its absolute brightness.

Suppose the survey places a galaxy ten ruler lengths away. A supernova beyond it
is 1,400 megaparsecs away. **Each ruler length can be at most 140 megaparsecs.**
We can make that comparison using the order of the corrected redshifts.

## One comparison

Use [the DESI measurements](../checks/distances.md). Write $X_i=D_M(z_i)/r_d$
for the transverse measurement at redshift $z_i$. Let a supernova have corrected
redshift $z\ge z_i$. Assume $D_M$ is nondecreasing. Flat expanding models with
$H(z)>0$ have this property, even if the expansion speeds up or slows down many
times.

Use the
[brightness relation](two_distances.md#does-the-shape-work-for-supernovae) with
no loss of photons or evolution of the standardized brightness. The observed
heliocentric redshift $z_{\mathrm{hel}}$ enters the flux factor. With distances
in megaparsecs and $\kappa=5/\ln 10$,

$$
m-M-25-\kappa\ln(1+z_{\mathrm{hel}})
=\kappa\ln D_M(z)\ \ge\ \kappa\ln r_d+\kappa\ln X_i.
$$

There is no $H_0$ here. We also need no assumption about how much matter the
universe contains. We need the corrected redshifts to describe the expansion
well enough for the comparison.

The farther the supernova is beyond the survey point, the looser this bound
gets. That's a difficulty even if every measurement is perfect.

## Make use of the next survey point

Here is a stronger test with an extra assumption. In a flat model, suppose
$H(z)$ doesn't decrease as we look farther into the past. This holds for matter
plus a cosmological constant. It also follows in the flat
[volume model](expansion.md) whenever $\rho+p\ge0$, since
$\dot H=-4\pi\chi(\rho+p)$ in units with $c=1$.

Then $D_M'=c/H$ is nonincreasing. Between two survey points the graph of
distance lies on or above the line joining them. If $z$ is a fraction $t$ of the
way from $z_i$ to $z_{i+1}$, we have

$$
D_M(z)\ge r_d\big[(1-t)X_i+tX_{i+1}\big].
$$

Thus the observations constrain **any** such expansion history. The chord is a
lower bound. We don't have to decide where along the curve the expansion
changed.

## Average bounds that point the same way

Use all 199 Pantheon+ light curves between the first and last transverse DESI
measurements, at redshifts 0.510 and 2.330. Use the 77 Cepheid calibrator
entries to infer $M$ with nonnegative weights that minimize the variance of
their mean. We get $M=-19.250$. We use the joint covariance including the errors
the two groups share.

For the first test use just the nearest preceding survey point. For the second
use the chord. We tried several choices of weights for the distant supernovae.
They must be nonnegative and sum to one, so an upper bound remains an upper
bound.

| Test  | How we weight the supernovae | Entries with positive weight | Estimated upper bound on $r_d$ in Mpc | Bound increased by three errors |
| ----- | ---------------------------- | ---------------------------: | ------------------------------------: | ------------------------------: |
| Order | Equal                        |                          199 |                                148.38 |                          157.91 |
| Order | Favor nearby comparisons     |                           36 |                                133.44 |                          142.90 |
| Chord | Equal                        |                          199 |                                134.63 |                          142.94 |
| Chord | Favor precise measurements   |                          185 |                                134.52 |                          141.86 |
| Chord | Favor nearby comparisons     |                          185 |                                134.45 |                          141.80 |

For comparison, the [Planck base model](two_distances.md) gives
**$147.09\pm0.26$ Mpc**. The first row can't distinguish this ruler from a
shorter one. The second uses little of the sample and gives one light curve 15%
of the weight. The third uses the whole sample equally. If we also give all
calibrator entries equal weight, that row becomes 135.98 and 145.58.

The central bound in the third row would require a ruler at least **8.5%
shorter** than 147.09 Mpc, or an increase in the inferred supernova distances of
at least **9.25%** at fixed ruler, or a combination. The latter is a shift of
0.192 magnitudes. The two percentages differ because they have different
denominators. This comparison estimates what an explanation has to accomplish.
The upper bound isn't an estimate of the ruler's true length.

## How dependent is the order test on the weights?

For a transparent check, keep only supernovae with $z_i\le z\le(1+f)z_i$ and
give them equal weights. Keep the same calibration as in the table.

| $f$ | Entries | Central bound in Mpc | Gap from 147.09 in enlarged error units |
| --: | ------: | -------------------: | --------------------------------------: |
|  1% |       8 |               134.93 |                                    2.32 |
|  2% |      18 |               134.28 |                                    3.41 |
|  3% |      25 |               134.91 |                                    3.42 |
|  5% |      49 |               135.66 |                                    3.63 |
| 10% |      89 |               138.24 |                                    2.90 |

The [calculation](../checks/supernovae.md) includes these cuts and some
intermediate ones. All these comparisons use much of the same data. We developed
the procedure while looking at the data. The error ratios describe individual
contrasts. We do not quote a discovery significance from the best of them.

## Why not just turn up the strength early?

The acoustic ruler is the distance a sound disturbance could travel in the
primordial plasma before baryons stopped being dragged along by the photons. In
the homogeneous model,

$$
r_d=\int_{z_d}^{\infty}\frac{c_s(z)}{H(z)}\,dz.
$$

Try multiplying $H$ throughout that integral by the same number. Keep the sound
speed, the drag redshift and the densities as functions of redshift fixed for
this estimate. The third row needs a factor of at least
$147.09/134.63\simeq1.093$ at the central values. Since $H^2$ is proportional to
$\chi$ in the flat, matter and radiation dominated limit, this would mean about
**19% more strength**.

There are two problems.

1. If the same increase extended back to the formation of the light elements,
   compare it with the
   [abundance-only inference](https://arxiv.org/abs/1910.10730)
   $G_{\mathrm{BBN}}/G_0=0.98\pm0.06$ at 95.4% confidence. The central change
   lies well outside that interval. This test assumes the paper's nuclear and
   expansion physics. The bound itself also has uncertainty.
2. In the [field equation](../field/ten_velocities.md), replacing $\chi$ by a
   function while keeping matter conserved and $\Lambda$ constant gives
   $T_{\mu\nu}\nabla^\mu\chi=0$ by the Bianchi identity. In a homogeneous
   universe with nonzero density this requires $\dot\chi=0$. Changing only the
   coefficient is inconsistent.

Changing the early expansion would generally also change the drag redshift, the
microwave pattern and the inference of the ruler. The simple rescaling is a
diagnostic. A viable alternative would have to recalculate them together.

## What would invalidate the distance comparison?

The survey measures clustering across redshift windows. We have used its
compressed estimates as point measurements, as in an ordinary smooth expansion
fit. Rapid changes inside a window could invalidate that step. We also rely on
the stellar calibration, corrections for motion and selection, a universal
standardized brightness, the propagation law for light and a single comoving
acoustic scale. We haven't reproduced those measurement pipelines. The Planck
value for the ruler is conditional on its early physics and the rest of its fit.

The results make it difficult to keep **all** these ingredients and solve the
discrepancy solely by adjusting late expansion. They don't tell us which
ingredient to change. [Martinelli and Sapone](https://arxiv.org/abs/2606.16844)
study related comparisons with other distance indicators. Our calculation uses
the one-sided inequalities above.

## Details of the calculation

**A linear bound in log distances.** For each supernova let $R_i$ be the
coefficients of its survey points. Either there is just a one at the preceding
point, or there are two entries $1-t,t$. Pick positive reference distances
$h_i=\ln(1+z_i)$, proportional to the distances for constant expansion speed in
flat space. Put $N=\sum R_i h_i$ and $A_i=R_i h_i/N$. Concavity of the logarithm
gives

$$
\ln\sum_i R_i X_i
=\ln N+\ln\sum_i A_i X_i/h_i
\ge \ln N+\sum_i A_i\ln(X_i/h_i).
$$

This loses a little power but keeps the direction of the bound. The reference
distances don't need to be correct. For a single preceding point the inequality
is an equality.

**Weights.** Let $V$ be the covariance of the distant magnitudes after
subtracting the common calibrator estimate. For precision alone minimize
$w^{\mathsf T}Vw$ over nonnegative weights summing to one. To favor nearby
comparisons add $(w^{\mathsf T}g)^2$ to that objective, where
$g=\kappa\ln[\ln(1+z)/N]$ for each supernova. This is the slack the comparison
would have under constant expansion speed. The choice uses redshifts and the
covariance. It uses neither the measured magnitudes nor the measured values of
the galaxy distances.

**Errors in logarithms.** After averaging, let $a_i$ be the weighted
coefficients of $\ln X_i$. Write the estimated upper bound as $U$. For a
reference ruler $r_*$ the discrepancy in magnitudes is $\kappa\ln(r_*/U)$. In
the absence of measurement errors it should be nonpositive if all the
assumptions hold.

An upward fluctuation of a log measurement obeys
$\ln(\widehat X/X)\le(\widehat X-X)/X$, also when the fluctuation is negative.
With the nonnegative coefficients above, the positive discrepancy is therefore
bounded above by the corresponding linear error using **true** distances in the
denominators. To allow for their uncertainty, replace each denominator by the
observed value minus six standard errors. All remain positive. The survey
covariance has zero cross terms between these six transverse entries. For
independent Gaussian survey, stellar and reference errors, the enlarged variance
for the comparison is

$$
w^{\mathsf T}Vw+\kappa^2\sum_i
\left(\frac{a_i s_i}{\widehat X_i-6s_i}\right)^2+
\kappa^2\left(\frac{s_*}{\widehat r_*-6s_*}\right)^2.
$$

Here $s_i,s_*$ are the quoted errors. For the last column of the first table
omit the reference term, take the square root, multiply by $3/\kappa$,
exponentiate and multiply by $U$. For a fixed choice of weights the enlarged
denominators' error allowances fail only if a measurement overshoots its true
value by more than six errors. A union bound adds at most seven such Gaussian
tail probabilities. This calculation cannot cover unknown systematics or correct
for searching among different tests.

[Data and code](../checks/supernovae.md) · [Source record](../verification.md)
