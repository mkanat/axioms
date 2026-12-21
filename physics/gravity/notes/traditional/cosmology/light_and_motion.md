# Do light and matter measure the same pull?

> **[Traditional physics and experiments](../README.md)** · Comparing light
> deflection and matter motion requires a lensing model and a growth model.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

[Galaxies appear to gain momentum](lasting_pull.md) as they fall toward the
denser parts of the universe. We can also see the effect of those regions on
passing light. Can we take the second observation and predict the first?

Here is one comparison. Take the change in galaxy motion between redshifts 0.698
and 0.380. Express it as the logarithm of the ratio of two momenta. We get
**$0.235\pm0.142$** from motions and distances. From light bending relative to
the flows at intermediate epochs, three estimates are **0.207, 0.206 and
0.243**. They agree within the present precision. The three estimates share
galaxies.

## What changes at the next present?

In the [expanding drawing](expansion.md) write $a=1/(1+z)$ and $H=\dot a/a$. Use
the reference light speed as one. Allow small changes in the
[mechanism comparison](../field/ten_velocities.md) from place to place,

$$
D(v)=1+2\Psi-a^2(1-2\Phi)|v|^2.
$$

Here $v$ is the coordinate step and $u=av$ the leading local velocity. The two
names distinguish a change in the squared response of a resting mechanism from a
change in the cost of motion. Keep only first-order gravitational effects for
this calculation.

- For a slow freely falling body, the action per unit mass depends on
  $a^2|v|^2/2-\Psi$ at leading order. Its momentum changes according to
  $d(au)/dn=-\nabla\Psi$. A dot or a derivative in $n$ refers to the same
  sequence of presents everywhere.
- For light the zero of $D$ gives a coordinate speed $(1+\Psi+\Phi)/a$ to first
  order. Gradients of **the sum** enter the bending of the rays. One can see
  this from the light Hamiltonian $(1+\Psi+\Phi)|p|/a$.

In the [smooth field law](../field/falling_probes.md) the part of the linearized
spatial equation that distinguishes directions relates the traceless second
derivatives of $\Phi-\Psi$ to directional stress. With that stress negligible a
nonzero spatial Fourier mode has $\Phi=\Psi$. Thus the light response should
contain twice the potential that accelerates matter. We already tested the
[nearby version of this comparison](../stars/solar_and_laboratory.md).

## An equation between two observations

Use the same assumptions about coherent motion as in the
[coasting calculation](../checks/coasting.md). Write
$\theta=-\nabla\cdot u/(aH)$, taking derivatives in the comoving drawing. A
positive value means flow inward. Taking the divergence of the momentum equation
gives

$$
\frac{d}{dn}(a^2 H\theta)=\nabla^2\Psi.
$$

There is an observed statistic called $E_G$. In the large-scale limit its
intended value for the same pattern of fluctuations is

$$
E_G(z)=\frac{\nabla^2(\Psi+\Phi)}
               {3H_0^2(1+z)\theta}.
$$

Gravitational lensing supplies information about the numerator. Galaxy
clustering and redshift distortions help convert it to a ratio to the flow. A
common factor in the amplitude of the pattern cancels.

Divide the momentum equation by $a^2 H\theta$ and use $dz/dn=-(1+z)H$. With
equal potentials the result between a low and a high redshift is

# $$ \boxed{ \underbrace{\ln\frac{p(z_l)}{p(z_h)}}_{T}

\underbrace{\frac32\int_{z_l}^{z_h} \frac{(1+z)^2 E_G(z)}{E(z)^2}\,dz}_{I}
},\qquad E=H/H_0. $$

Here $p=B/[y(1+z)^2]$ is the [motion ratio](lasting_pull.md), with $B=f\sigma_8$
and $y=c/(Hr_d)$. For fixed shape and scale-independent growth, $B$ traces the
amplitude of $\theta$ up to a constant. The early ruler $r_d$, the initial
amplitude and the overall strength of the sources all cancel. We still need the
relative expansion history $E(z)$ for the integral.

This integrates a
[known test of the two gravitational potentials](https://arxiv.org/abs/1311.4765).
The authors use the opposite sign for the spatial potential. If the light
response were $r$ times the predicted response at fixed acceleration, the
integrand would have to be divided by $r$. The test would also respond to a
nongravitational force on galaxies or a difference between the motion of
galaxies and the motion of the matter they trace.

## Put in the measurements

We use the joint [SDSS distances and growth](https://arxiv.org/abs/2007.08991)
for the left side. The quoted errors propagate the supplied covariance including
the correlations of the motions with the distances. We checked the logarithms by
drawing 100,000 synthetic measurements.

On the right we use
[DESI galaxies with three surveys of background shapes](https://arxiv.org/abs/2507.16098)
and, for the longer interval, the
[quasar comparison with microwave background lensing](https://arxiv.org/abs/2007.12607).
Take the scale-averaged maximum-likelihood estimates from the
[public table](https://doi.org/10.5281/zenodo.15726063) and interpolate linearly
in redshift. Use the flat matter plus constant expansion curve at
$\Omega_m=0.3153$ as a first estimate of $E$. We supply no model of the
variation of $E_G$ between measurements beyond the interpolation.

| Interval       | From motions $T$ | KiDS $I$ | DES $I$ | HSC $I$ |
| -------------- | ---------------: | -------: | ------: | ------: |
| 0.380 to 0.698 |  $0.235\pm0.142$ |    0.207 |   0.206 |   0.243 |
| 0.380 to 1.480 |  $0.614\pm0.152$ |    0.666 |   0.595 |   0.720 |

How uncertain are the integrals? For the first row the weights on the
measurements at 0.35, 0.50 and 0.70 are 0.0914, 0.3318 and 0.1904. Even letting
the errors align, the standard deviations propagated from the published bars are
at most 0.048, 0.047 and 0.049 respectively after rounding up. For the second
row the bounds are 0.198, 0.180 and 0.137. These bounds omit any common bias,
interpolation error and uncertainty in $E(z)$. There is no assumption that
lensing and motion errors average down independently. The quasar estimates in
particular use overlapping observations.

Several changes give a sense of the limitations.

- Using the [DESI distance estimate](expansion.md#try-the-whole-distance-curve)
  $\Omega_m=0.2975$ changes the first row of integrals to 0.212, 0.211, 0.250.
- Using the direct estimates in place of the maximum-likelihood estimates gives
  0.215, 0.214, 0.241 at the original matter fraction.
- Using the alternative jackknife estimate for the quasars lowers each integral
  on the second row by 0.019.
- In the smooth matter plus constant model, linear interpolation of the
  theoretical values instead of integration of the full curve changes the two
  integrals by 0.0007 and 0.0030. A new feature between bins could give a larger
  change.

We can check one approximation inside the
[model for growth](growing_structure.md). At the mean Planck inputs, calculate
the velocities and the bending potential separately for three wave numbers near
0.01, 0.05 and 0.10 in units of $h$ per megaparsec. Here $h$ denotes the usual
dimensionless Hubble parameter. Including radiation and neutrinos, the two sides
agree to within $4\times10^{-8}$ at each wave number in both intervals. Using
the motion smoothed over a radius of $8/h$ megaparsecs gives 0.2505 and 0.7612,
within 0.001 of all six corresponding results. That agreement tests the
calculation and the approximation within this model. It places no such bound on
the observational errors.

The observations allow the predicted equality. They would also allow appreciable
departures. This test is particularly insensitive to a common rescaling of the
matter fluctuations. The [absolute measurements](growing_structure.md) give us a
way to look for that.

[Reproduce the calculation](../checks/growth.md) ·
[Sources](../verification.md#galaxy-motions-and-light)
