# Which positions belong to the previous mark?

> **[Traditional physics and experiments](../README.md)** · The choice of which
> positions determine the pull is tested with an orbital approximation and
> measured timings.

[Gravity](../../../README.md) ·
[Early Rules of attraction](../../topics/early_rules.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

The original rectangle puts both bodies where they are **now** in both rows. It
gives the [wrong direction of orbital drift](turning_points.md) for a
well-resolved mildly eccentric binary. What changes if we use their recorded
positions **then** for the old comparison?

An orbit can now turn forward. There is also a second prediction. While the
bodies are separating, the older distance is smaller and the pull is stronger.
While they approach, the reverse happens. The pull tends to take energy out of
the radial motion. If this is the whole explanation of the shortening of two
binary orbits, their relative rates disagree with the prediction by a factor of
about **26**.

## The geometric choice

Let $P,T$ be the previous and present time marks. Use one gap as the length
unit. Let $x=B-A$ be the present relative vector, $y=B_- - A_-$ the recorded
one, $r=|x|$ and $e_x=x/r$. The records are the Collections from
[§9 of the gravity paper](../../../../gravity_from_similarity.md#91-how-to-keep-a-position).

Compare the line from $(T,A)$ to $(T,B)$ with the line from $(T,A_-)$ to
$(P,B_-)$. Apart from a common factor $1/2$, their directions are $(x,0)$ and
$(y,-1)$. Both old positions are used so that adding a common motion to both
bodies leaves the answer unchanged.

Project a unit step in the present direction onto each line and back onto that
direction. Take the present result less the older one. This is a choice of
projection, order and sign. Starting with a vertical time step, as in the
earlier unsigned construction, would give a different result for a moving pair.

For two individual Entities put $N=2$. For compact groups moving as units let
$N$ be the two counts added together. The inward change of the relative step has
magnitude

$$
f=N\left(1-\frac{(e_x\cdot y)^2}{1+|y|^2}\right)
  =N\frac{1+L^2/r^2}{1+|y|^2},\qquad L=|y\times x|.
$$

This follows by separating $y$ into components along and across $x$. The update
is $x_{\mathrm{next}}=2x-y-f e_x$. Hence $x\times x_{\mathrm{next}}=y\times x$
exactly. We stay in the original plane and $L$ is constant.

For $y=x$ we recover $N/(1+r^2)$. For a pair at the same old and new distance
whose line turned through angle $\theta$, the numerator acquires the factor
$1+r^2\sin^2\theta$. A sideways step matters even if the distance did not
change.

This is a numerical hypothesis about motion in drawings. Like the original
projection it encounters the
[finite-decision obstruction](../../axioms/finite_decisions.md) already at rest.

## A test without a time calibration

Use the regime of large distances in ruler gaps, small steps in gaps per tick,
many ticks per orbit, and slow changes from cycle to cycle. Treat the bodies as
isolated compact groups with no internal motion affecting the result. Work to
leading order at fixed eccentricity $0<e<1$. Let $P_b$ be the measured orbital
period and $\dot P_b$ its change per unit of time, with period and time in the
same units. For a slowly evolving orbit this derivative is the fractional change
of period over one revolution.

For two systems the prediction is

$$
\frac{|\dot P_{b,1}|}{|\dot P_{b,2}|}
\simeq
\frac{P_{b,2}}{P_{b,1}}\left(\frac{e_1}{e_2}\right)^2
\left(\frac{1-e_2^2}{1-e_1^2}\right)^{5/2}.
$$

The right side uses periods and eccentricities alone. The tick must be common to
the systems in comparable reporting units. No mass, gravitational constant,
numerical gap or tick duration enters the prediction.

| Timing quantity                           |   Double Pulsar | Hulse–Taylor binary |
| ----------------------------------------- | --------------: | ------------------: |
| Period in days                            | 0.1022515592973 |      0.322997448911 |
| Eccentricity                              |     0.087777023 |           0.6171334 |
| Fitted $-\dot P_b$ in units of $10^{-12}$ |        1.247920 |               2.423 |
| After reported kinematic corrections      |        1.247752 |               2.396 |

The Double Pulsar values are from
[Kramer et al., Table IV](https://arxiv.org/pdf/2112.06795#page=20) and their
[intrinsic period change](https://arxiv.org/pdf/2112.06795#page=23). The
Hulse–Taylor data are the values tabulated by
[Will, Table 7](https://arxiv.org/pdf/1403.7377#page=67) and the
[correction discussed there](https://arxiv.org/pdf/1403.7377#page=69). These are
specific published fits. The timing eccentricities are used as leading orbital
eccentricities. The published corrections model effects such as relative
Galactic acceleration.

| Ratio, Double Pulsar divided by Hulse–Taylor |    Value |
| -------------------------------------------- | -------: |
| Leading prediction                           | 0.019652 |
| From the fitted rates                        | 0.515031 |
| After reported corrections                   | 0.520765 |

The discrepancy is present before and after the corrections. The comparison
assumes that the reported evolution represents orbital motion in this regime and
attributes its intrinsic part to this one interaction. This is a test of that
account. We have no pulse arrival model here and make no inference about time
itself from the clocks.

## Where the formula comes from

Use a dot for differentiation with respect to tick count. The leading term
$N/r^2$ gives an ellipse with semimajor axis $a$, eccentricity $e$,
$p=a(1-e^2)=L^2/N$, leading period in ticks $P_0=2\pi a^{3/2}/\sqrt N$, and
energy per unit relative inertia $E=-N/(2a)$. These follow by solving the
leading radial equation and dividing the ellipse area by the swept area per tick
$L/2$.

Since $|y|\simeq r-\dot r$, the first corrections to the inward pull are

$$
f\simeq\frac{N}{r^2}
\left(1+\frac{L^2}{r^2}+2\frac{\dot r}{r}\right).
$$

The discarded terms include the finite-gap correction of relative size $1/r^2$,
products of the displayed small corrections, and higher orders in the angular
advance per tick. The centered left side of the difference equation has no
first-order time lag.

**Turning.** Keep the sideways term. Set $u=1/r$ and differentiate with respect
to orbital angle $\phi$. Conservation of area gives

$$
u''+u\simeq 1/p+Nu^2.
$$

Substitute the leading $u=(1+e\cos\phi)/p$ on the right. Its $\cos\phi$ term is
$2Ne/p^2$. A shifted cosine $e\cos((1-k)\phi)/p$ on the left supplies $2ke/p$ to
first order, so the extra turns per radial cycle are $k\simeq N/p>0$. This
predicts a direction. Its size depends on a count and a scale.

**Loss.** The sideways correction is conservative at fixed $L$. The term odd in
radial motion gives $\dot E\simeq-2N\dot r^2/r^3$. Use $\dot r=(N/L)e\sin\phi$
and $dt=r^2d\phi/L$. Since the integral of $\sin^2\phi(1+e\cos\phi)$ over a turn
is $\pi$,

$$
\Delta E\simeq-\frac{2\pi N^3 e^2}{L^3p},\qquad
\frac{\Delta P_0}{P_0}\simeq\frac{3a}{N}\Delta E
=-\frac{12\pi^2}{P_0}\frac{e^2}{(1-e^2)^{5/2}}.
$$

Taking the ratio for two systems eliminates the common conversion from ticks to
measured periods. A direct integration of the discrete recurrence checks both
expansions without computing $G$ or fitting any parameter.

| Count | Initial $a$ | Initial $e$ | Simulated $k$ / leading $k$ | Simulated loss / leading loss |
| ----: | ----------: | ----------: | --------------------------: | ----------------------------: |
|     2 |         400 |     0.08778 |                      1.0115 |                        0.8849 |
|     2 |        1600 |     0.08778 |                      1.0028 |                        0.9711 |
|     2 |         400 |       0.617 |                      1.0198 |                        0.9325 |
|     2 |        1600 |       0.617 |                      1.0049 |                        0.9845 |

The example sizes were chosen to test convergence. The comparison with the
binaries uses the weak, resolved limit. Stronger motion would require a separate
calculation.

## A check directly on the tick equation

On a circle set $c=\cos\theta$, $d=2(1-c)$, $Q=N/[r(1+r^2)]$. The exact circular
condition is

$$
d=Q(1+r^2\sin^2\theta),\qquad
\sin^2\theta=d-d^2/4.
$$

Let $p_t=2r^2\sin^2\theta/(1+r^2\sin^2\theta)$ and $p_r=2r^2/(1+r^2)$. At fixed
$L$ these are the negative logarithmic derivatives of $f$ with respect to the
present and preceding radii. On the acute branch the radial components of the
adjacent vectors are $\sqrt{r_{i\pm1}^2-L^2/r_i^2}$. Linearizing their sum
$2r_i-f_i$ gives for a perturbation $u_i$ of the radius

$$
u_{i+1}=(2c-2\sin^2\theta+c p_t d)u_i-(1-cp_r d)u_{i-1}.
$$

For complex conjugate roots the amplitude factor per tick is
$\rho=\sqrt{1-cp_r d}$ and the radial phase $\psi$ satisfies
$2\rho\cos\psi=2c-2\sin^2\theta+c p_t d$. For example, with two Entities and
$r=100$, $\theta/\psi-1\simeq0.02051$ and the log of the amplitude changes by
about $-0.00916$ per radial cycle. The inward response alone can give both
forward drift and damping.

## Why radial damping has a limit

An exactly circular solution here stays circular. For a leading Kepler ellipse
with fixed $L$ and $N$, $p$ stays fixed. The most the period can shorten by
damping all eccentricity is therefore

$$
1-\frac{P_{\mathrm{circular}}}{P_{\mathrm{initial}}}
=1-(1-e^2)^{3/2}\simeq \tfrac32 e^2.
$$

For context, [Will, Table 8](https://arxiv.org/pdf/1403.7377#page=73) lists
$e=(3.4\pm1.1)\times10^{-7}$ and $-\dot P_b=(2.6\pm0.3)\times10^{-14}$ for PSR
J1738+0333. At those central values the change available from circularization is
about $1.7\times10^{-13}$, only about seven orbits at that rate. This
illustrates the problem of sustained shrinking with fixed area. It is a
leading-order estimate, sensitive to the interpretation of very small
eccentricities.

## An atom is a Collection

For each pair of constituents the numerator contains the square of their
relative transverse step in ruler units. Suppose a small probe has two
constituents stepping oppositely across the line of sight at speed $w$ gaps per
tick. Even with a stationary center, the two leading numerators are both $1+w^2$
against a stationary distant source. Their internal pulls cancel. The extra
contribution to the pull from the source survives averaging. This assumes a
nearly uniform field over the previous and current positions.

Thus treating a compact body as a single co-moving group in this variant needs a
physical justification. Varying the number of Entities alone does not fix the
ratio above. Internal motion, changing structure, additional interactions or
transfer of angular momentum would require a new calculation.

[Reproduce the projection, numerical integrations and data comparison](orbital_checks.md#using-the-previous-positions)
with Python 3.
