# Can we tell whether the expansion has sped up?

[Gravity](../../README.md) · [Expansion and structure](README.md)

[Seven falling balls](../field/falling_probes.md) ·
[Distances and code](../checks/distances.md)

Keep two points on the drawing fixed. Let the material ruler between them change
in the same way everywhere. If it takes twice as many copies of the ruler to
span the gap as it used to, the distance measured by matter has doubled. A flash
of light has twice as far to go in those units.

We can describe a whole expanding universe that way. In the
[step comparison](../field/ten_velocities.md) set $w=0$, $A=1$ and $Q=a(n)^2I$.
At present set $a=1$. A step $v$ has squared internal rate

$$
D(v)=1-a^2|v|^2.
$$

Freely moving bodies at fixed coordinates keep that motion. Their internal rate
is one at every epoch. A light signal has coordinate speed $1/a$. Its coordinate
momentum is conserved by spatial uniformity. The Hamiltonian for light gives
frequency proportional to $1/a$. Compare the received frequency with the
emission frequency and we obtain the redshift $z$,

$$
1+z=\frac{1}{a_{\mathrm{emission}}}.
$$

The same sequence of presents is used throughout. This example assumes that the
local mechanisms used as standards repeat the same way at rest and that signal
propagation follows the common Rule.

## Use a ruler of unknown length

There is a small preference for pairs of galaxies to be separated by a
particular distance. It comes from sound propagation in the early plasma.
Suppose we can recognize that pattern at different epochs, and that its length
$r_d$ in the drawing stays the same. We can use it even if we don't know how
long it is.

Along the line of sight the pattern spans a difference in redshift. Across the
sky it spans an angle. The [DESI survey](https://arxiv.org/abs/2503.14738)
reports these comparisons as distances divided by $r_d$. Use $H=\dot a/a$. Here
and below a dot means change per reference time unit, with $c$ restored for
lengths. In the flat case the radial and transverse distances and the volume
combination are

$$
D_H(z)=\frac{c}{H(z)},\qquad
D_M(z)=\int_0^z D_H(t)\,dt,\qquad
D_V(z)^3=zD_M(z)^2D_H(z).
$$

The integral follows by adding the successive light steps. For the nearest group
of galaxies DESI gives the volume combination. For the others we have the two
directions separately.

Here is the test suggested by
[Will Sutherland](https://arxiv.org/abs/1105.3838). Calculate a number that gets
**smaller** when the universe expands faster,

$$
B(z)=\frac{(1+z)D_H(z)}{r_d}=\frac{c}{r_d\dot a}.
$$

Write $L=\ln(1+z)$. Then $D_M/r_d=\int_0^L B\,dL$. The first group of galaxies
at $z_0=0.295$ tells us a combination of the average of $B$ over that interval
and its value at the far end,

$$
S=\frac{D_V(z_0)/r_d}
{\left[z_0\ln^2(1+z_0)/(1+z_0)\right]^{1/3}}
=\left(\overline B^2 B(z_0)\right)^{1/3}.
$$

Suppose the expansion speed has only held steady or slowed down. At any earlier
epoch $z>z_0$ it must have been at least as fast as during the whole recent
interval. So $B(z)$ must be no larger than **either** number entering $S$. The
prediction is

$$
\boxed{B(z)\le S.}
$$

## Check every available comparison

From the [public likelihood](../checks/distances.md) we get $S=32.044\pm0.307$.
The last column divides the difference by its standard error, with the same
first measurement entering all six rows.

| Earlier redshift |    $B$ |    $B-S$ | Difference in standard errors |
| ---------------: | -----: | -------: | ----------------------------: |
|            0.510 | 33.013 |    0.969 |                          1.35 |
|            0.706 | 33.191 |    1.147 |                          1.77 |
|            0.934 | 34.119 |    2.075 |                          4.19 |
|            1.321 | 32.903 |    0.859 |                          1.42 |
|            1.484 | 31.837 | $-0.206$ |                       $-0.16$ |
|            2.330 | 28.743 | $-3.301$ |                       $-7.25$ |

![The inverse speed at redshift 0.934 is well above the recent comparison. The inverse speed at 2.33 is below it.](../figures/expansion_speed.svg)

_The green band is the recent measurement $S$ with one standard error. Each blue
point gives $B$ with its own standard error. A point above the band means a
**slower** earlier expansion._

The third row points to an increase in expansion speed at some point since
$z=0.934$. Using central values, at least one epoch between $z=0.295$ and today
must have had a speed at least $34.119/32.044=1.065$ times the speed at
$z=0.934$. The interval average cannot be smaller than every value in it. This
doesn't tell us whether the speed is increasing **today**.

Under the no-acceleration hypothesis the chance that at least one of these six
differences reaches 4.19 standard errors in the positive direction is at most
about $8.4\times10^{-5}$ in the supplied Gaussian approximation. The one-sided
equivalent is 3.76 standard deviations. The
[calculation](../checks/distances.md#comparing-one-volume-with-six-radial-distances)
accounts for the common measurement. It covers the choice among these six
redshifts, without a correction for exploring other kinds of tests.

[Herold, Addison and Riess](https://arxiv.org/abs/2610.40785) analyzed this same
comparison and two others. For this one they report 4.31 before and 4.06 after
accounting for a choice among three redshifts. Using the errors from their table
gives 4.31 here too. We use the slightly larger errors from the public
covariance and include all six redshifts.

## What does this rule out?

For a homogeneous, isotropic source the
[volume Rule](../field/ten_velocities.md) with no background term gives, in
units with $c=1$,

$$
\frac{\ddot a}{a}=-\frac{4\pi\chi}{3}(\rho+3p),
\qquad H^2+\frac{K}{a^2}=\frac{8\pi\chi}{3}\rho.
$$

Here $p$ is pressure in any one direction and $K$ is the constant spatial
curvature parameter in the effective metric. The first equation follows from the
relative acceleration of neighbors along each of the three axes. The second is
the time component of the field equation. In particular, for $K=0$ the mixed
time and space components of the Einstein tensor are $-3H^2$ and
$-2\ddot a/a-H^2$.

Add any amount of ordinary, slowly moving matter. Put it in galaxies or between
them. Leave it dark if we like. On assuming a smooth, homogeneous description
with $\rho\ge0$, $p\ge0$ and positive strength, this can only slow the
expansion. **The missing pull in [galaxies](../galaxies/galaxies.md) and the
increase of expansion speed require different properties.**

We can even drop the restriction to flat physical distances for this particular
test. In open space the transverse distance is larger than the radial integral,
so $S$ can only increase. Closed space requires
[a further argument](#could-positive-curvature-hide-the-effect).

## What if the Observer compares two launches?

In the original Rule a single group of falling bodies tells us the absolute
amount of focusing. Suppose we ask only for **the difference** between two
groups launched at different velocities from the same event.

Let $F(u)=-V''/V$ at release. For two unit timelike velocities $u,v$, try

$$
F(u)-F(v)=8\pi\chi\,[\rho(u)-\rho(v)].
$$

The factor is the one obtained by subtracting the two
[earlier equations](../field/ten_velocities.md#what-changes-the-comparisons-themselves).
This drops a condition. Any contribution that looks the same to both launches
cancels. The tensor $R_{\mu\nu}-8\pi\chi T_{\mu\nu}$ then gives the same number
on every unit timelike velocity. By the same
[quadratic argument](../field/ten_velocities.md) it is a multiple of
$g_{\mu\nu}$. Subtract half the curvature trace and use conservation. The
multiple in the resulting equation must be constant on each connected region,

$$
G_{\mu\nu}+\Lambda g_{\mu\nu}=8\pi\chi T_{\mu\nu}.
$$

This is the
[trace-free formulation discussed by Ellis and colleagues](https://arxiv.org/abs/1008.1196).
One can equally keep the absolute Rule and supply an extra uniform energy
density $\rho_v=\Lambda/(8\pi\chi)$ with $p_v=-\rho_v$. In the acceleration
equation it contributes $+\Lambda/3$. In the difference formulation a single
initial comparison of expansion, curvature and density fixes the integration
constant. **Neither formulation predicts its value.** Allowing an arbitrary
function of the present in its place would violate conservation.

## Try the whole distance curve

For flat space with pressureless matter and constant $\Lambda$, conservation
gives $\rho_m\propto a^{-3}$. At these redshifts neglect radiation for the
distance calculation. The expansion equation gives

$$
E(z)^2=\frac{H(z)^2}{H_0^2}
=1+\Omega_m\big[(1+z)^3-1\big].
$$

$\Omega_m$ is the fraction of the present critical density in matter. $H_0$ is
the expansion rate today. There is one common scale $c/(H_0r_d)$ for all
thirteen numbers. Choose it to minimize the sum of squared errors using the full
inverse covariance. If we also fit the matter fraction we have eleven degrees of
freedom. Otherwise we have twelve.

| Expansion model                                                                                  | Matter fraction | Squared error |
| ------------------------------------------------------------------------------------------------ | --------------: | ------------: |
| Flat, pressureless matter alone                                                                  |               1 |       1420.18 |
| Open or flat, pressureless matter alone                                                          |      Best 0.203 |        223.91 |
| Flat, constant expansion speed                                                                   |               — |        187.09 |
| Flat, matter plus constant, using the [Planck](https://arxiv.org/abs/1807.06209) matter fraction |          0.3153 |         14.28 |
| Flat, matter plus constant, fitting the fraction                                                 |     Best 0.2975 |         10.27 |

The last fit gives a one-standard-error interval of 0.2890 to 0.3062. The survey
reported $0.2975\pm0.0086$. The fourth row is more interesting for prediction.
It uses an estimate of the matter fraction obtained elsewhere.
[What happens when we carry over the scale as well?](two_distances.md)

## Could positive curvature hide the effect?

Here we use the field equations, unlike the flat distance comparison. Assume
$K>0$, expansion throughout the interval, nonnegative density and pressure, and
no constant term. Set $c=1$. Let $x$ be the radial integral, increasing into the
past, and $g=\dot a>0$. Then

$$
\frac{dL}{dx}=g,\qquad
\frac{dg}{dx}=-a\ddot a\ge\frac{g^2+K}{2}.
$$

For $k=\sqrt K$, the derivative of $\arctan(g/k)$ is at least $k/2$. Hence
$g\ge k\tan(kx/2)$ and $L\ge-2\ln\cos(kx/2)$. Up to $z_0=0.295$, this gives
$kx\le 2\arctan\sqrt{z_0}<\pi/2$.

The transverse distance is $D_M=\sin(kx)/k$. On this interval $(g^2+K)/2\ge gk$,
so

$$
\frac{d}{dx}(gD_M-L)
\ge g\big[\sin(kx)+\cos(kx)-1\big]\ge0.
$$

Starting at zero gives $D_M(z_0)\ge L_0/g(z_0)$. Thus $S\ge B(z_0)$ even with
this curvature. The first inequality also gives $d\ln g/dL\ge1/2$. We obtain the
still stronger requirement

$$
S\ge\sqrt{\frac{1+z}{1+z_0}}B(z).
$$

At 0.934 the right side is about 41.70. The measured $S$ is 32.04. Positive
curvature cannot save this matter model. This argument doesn't cover closed
models with negative pressure or arbitrary new Rules for the propagation of
light.

[Calculation](../checks/distances.md) · [Source record](../verification.md)
