# Can we tell whether the expansion has sped up?

> **[Traditional physics and experiments](../README.md)** · An expansion model
> connects distance and redshift measurements to the motion of matter.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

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

![The inverse speed at redshift 0.934 is well above the recent comparison. The inverse speed at 2.33 is below it.](../../figures/expansion_speed.svg)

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

## Could the atoms be changing?

Imagine a distant atom that completed two cycles in sixteen ticks. Here the same
kind of atom completes four. Suppose the light brings us the original rhythm
unchanged. Comparing it with the local atom gives a redshift of one.

![The earlier atom and the arriving light repeat twice in sixteen ticks. The local atom repeats four times.](../../figures/clock_terms.svg)

Try a different assignment of the [two squares](../field/ten_velocities.md) from
the one at the start of this note. Use the same time ruler. Let the rate of
every material mechanism at rest be multiplied by $f$ and let its ruler be
shorter by the same factor. Set $f=1$ here today. Try

$$
D(v)=f^2(1-|v|^2).
$$

Light travels one gap each tick. Keep the galaxies at fixed places on a flat
drawing apart from their local motions. Their distances in material units grow
as $f$. We see $1+z=1/f_{\mathrm{emission}}$. A free slow body keeps its
momentum, now proportional to $f v$. All these comparisons work as in the
[earlier description](#use-a-ruler-of-unknown-length) with $a=f$. This leaves
open **which physical Rules give us the change**.

[Luke Hutchison, Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1047-L1082)
points out a problem if we keep the gravitational coefficient fixed in that
drawing. Here are two tests in our terms.

### What would the local pair do?

Use the
[shared phase](../paths/one_pair.md#how-much-does-either-body-contribute) of a
pair held at rest. Give the two bodies rest increments $fb_A,fb_B$ per tick.
Write $k$ for the multiplier between these **per-tick** increments. At an epoch
when $f$ is effectively constant during an experiment lasting $T$ material units
at separation $R$ in material units, the drawing uses $T/f$ ticks and $R/f$
gaps. The phase is

$$
k(fb_A)(fb_B)\frac{T/f}{R/f}
=\boxed{k f^2}\, b_A b_B\frac{T}{R}.
$$

If all atomic frequencies double and $k$ stays fixed, **the same laboratory
experiment gives four times the phase**. This comparison is about the phase
difference when the distance changes. A clock shared by both paths doesn't make
the effect disappear.

Does an orbit give the same factor? A changing inertia also changes the velocity
of an unforced body. We have to include that effect.
[Comparing three consecutive marks](../checks/distances.md#the-pull-over-three-marks)
gives exactly $k f^2$ on the inverse square for one proposed step. There is also
a background acceleration proportional to distance. It is negligible in the
Solar System for smooth changes on the scale of the age of the universe.

Take $H=70$ km/s/Mpc to set the scale. In the clock proposal $H$ is the
fractional growth of $f$ per unit **material clock reading**. Fixed $k$ requires
the measured strength per unit of matter to grow at $2H$, about
$1.43\times10^{-10}$ per year. The
[planetary fit](https://arxiv.org/pdf/2201.09804#page=5) allows an increase up
to $4.6\times10^{-14}$ per year after making allowances for the Sun.
[Laser ranging to the Moon](https://arxiv.org/pdf/2012.12032#page=9) gives a
separate check on the scale.

Drop the combination of a common rate change this large and a fixed $k$. This
uses a rate that persists locally during the observations and the
[assumptions of the orbital fits](../verification.md#a-changing-strength). With
fixed $k$ the allowed positive rate of change of $f$ would be at most about
**0.032%** of the rate needed today. That constrains the local drift. It gives
no such bound on the accumulated change billions of years ago.

We can keep the strength measured by matter fixed by using $k=\chi/f^2$, as in
[Hutchison's compensation](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1160-L1162).
In fact, using the original $M=\chi b$ directly with **material** readings gives
this prescription in the drawing. The comparison fixes the change of the
multiplier. It leaves its [absolute value](../strength/source_strength.md) open.

### How would the rate have to change?

Try giving a clock the same fractional increase at every mark. Each step of the
light then covers the same change in $\ln(1+z)$. The predicted transverse
distance in units of the survey ruler is a constant times $\ln(1+z)$. **The six
transverse distances alone fit this well.** Fitting the one constant gives a
squared error of 2.32 for five degrees of freedom.

Include the redshift intervals along the line of sight. In this drawing $B$
measures how many steps of light correspond to a given logarithmic change in
$f$, in units of the fixed acoustic ruler. The larger $B$, the smaller the
fractional increase per mark. Use the same
[distance comparisons](#check-every-available-comparison) as before.

| Epoch, in order from earlier to later | Inverse rate |
| ------------------------------------- | -----------: |
| $z=2.330$                             |        28.74 |
| $z=0.934$                             |        34.12 |
| Recent interval out to $z=0.295$      |        32.04 |

The last row is the combined reading $S$. A rate at least as large as the one
indicated by that row has to occur somewhere in the recent interval.

So the fractional increase per mark must first **fall**, then **rise**,
somewhere in this history. In the
[Gaussian test with all five interior redshifts](../checks/distances.md#test-for-a-slower-interval),
the data favor a fractional increase at least 2.8% faster on **both** sides of a
slower epoch, at a one-sided 95% confidence level. This uses the flat drawing
with a common survey ruler and smooth changes over each survey bin. It doesn't
locate an exact mark when the trend turned around. A fixed power of the number
of marks since setup would only give a decreasing fractional increase. Changing
the gravitational coefficient would leave this difficulty for that clock Rule.

## Could the expansion set the strength at each present?

Try to calculate gravity from the size of an electron ruler and the expansion
rate.
[Hutchison's proposal for today](../strength/source_strength.md#could-an-electron-and-the-expansion-rate-give-us-the-strength)
would give $G=B H_0$ with $B=\pi c^2 r_e^3/(2\hbar)$. Now make **our own**
proposal. At every new mark use the expansion rate at that mark.

$$
G=B H.
$$

The same strength that pulls on a planet should affect the expansion. We have to
let the expansion change in response. We can test the result without knowing
$B$, the mass of any galaxy or the length of the survey ruler.

### Squeeze a box

Follow a box that expands with the galaxies. Look back to when the same box was
smaller. Let $x=(1+z)^3$ count how many such smaller boxes would fill its
present volume. Write $u$ for energy per volume. For cold matter the box has
kept the same energy. Doubling $x$ doubles $u$. Light does more. Each photon
also had more energy in the smaller box.

Use the
[difference between two launches](#what-if-the-observer-compares-two-launches)
in flat space. Allow the part common to both launches to adjust as required by
conservation. With $p$ the pressure and $H>0$,

$$
\dot H=-\frac{4\pi G}{c^2}(u+p),\qquad
\dot u=-3H(u+p),\qquad
\frac{dH}{dx}=\frac{4\pi}{3c^2}\frac{G}{H}\frac{du}{dx}.
$$

For $G=BH$ this gives

$$
\boxed{H=H_*+\frac{4\pi B}{3c^2}u.}
$$

The integration constant $H_*$ can have either sign. With constant strength it
was **the square** of the rate that grew linearly with density. With this Rule
it is the rate itself. We get the same change by
[comparing two finite boxes](../checks/distances.md#compare-two-finite-boxes).

Assume $u+p\ge0$ and that pressure never goes down as we squeeze the box. This
includes [any mixture of freely moving populations](hidden_speeds.md) from cold
matter to light. Then $u$ increases or stays constant and its slope cannot
decrease. Indeed $x u'=u+p$ gives $x u''=p'$ with primes taken in $x$. **The
graph of $H$ against $x$ must bend upward or stay straight.**

### Three readings

Measure distances in copies of $r_d$. Put $d=D_H/r_d$, $V=D_V/r_d$ and
$F=1/d=H r_d/c$. Use three entries in the
[survey](../checks/distances.md#test-a-strength-that-follows-the-expansion).

| Redshift |    Reading | Quoted error |
| -------: | ---------: | -----------: |
|    0.295 |  $V=7.942$ |        0.076 |
|    0.934 | $d=17.641$ |        0.201 |
|    2.330 |  $d=8.632$ |        0.101 |

The nearest measurement gives a lower bound on $d_0$, the value today. Both
$d(0.295)$ and the average of $d$ from here to that group are at most $d_0$. The
formula for $V$ gives $d_0\ge 7.942/0.295=26.92$.

Now join the two farther measurements of $F$ by a straight line. Extend it back
to $x=1$ today. To bend upward, the graph has to start **on or above** that
extension. Use subscripts 0, 1 and 2 for today, redshift 0.934 and redshift
2.330. Put $r=(x_1-1)/(x_2-x_1)$. Then

$$
F_0\ge F_1-r(F_2-F_1)=0.04426,
\qquad d_0\le22.59.
$$

That permits at most **6.66** copies of the ruler for the nearest volume
distance. DESI reports **7.94**.

![The nearest volume distance is at least 7.64 even after shifting all readings by four errors. The other two allow at most 7.36.](../../figures/rate_limit.svg)

_Each row moves all three readings in whichever direction helps the Rule. The
bars show the upper and lower bounds. This check needs no independence between
the errors._

The same problem arises if $G/H$ increases into the past. We can say how much it
needs to fall **on average**. Average $G/H$ over each interval, weighting by the
increase in $u$. Since the second interval gains at least as much $u$ per unit
$x$ as the first,

$$
\frac{\langle G/H\rangle_{\mathrm{far}}}
{\langle G/H\rangle_{\mathrm{near}}}
\le r\,\frac{F_2-F_1}{F_1-F_0}
\le 0.636.
$$

The intervals meet at redshift 0.934. The last number uses the central readings.
It becomes 0.907 at four errors. This constrains how a proposed strength can
change. Multiplying every strength by the same number leaves the ratio alone.

### Can curvature save the Rule?

Curvature can change both the expansion and the angle subtended by the survey
ruler. We
[allowed both effects](../checks/distances.md#allow-either-sign-of-curvature).
Keep the transverse distance at 0.510 and the radial distance at 2.330. In
closed or flat space, and even with some open curvature, the radial distance at
0.934 comes out too large. Bend space farther in the open direction and the
transverse distance at 2.330 becomes too large instead. At the most extreme open
curvatures the radial distance at 0.934 is too short. There is **no curvature**
for which all four lie within four quoted errors each.

This uses the survey's compressed measurements at their effective redshifts, one
comoving ruler, stable local standards and the light propagation assumed here.
We haven't repeated the survey analysis for changes inside a redshift bin. Four
errors per reading is a tolerance check. It doesn't give the significance of a
discovery. We drop this extension of the Rule. A relation restricted to one
epoch makes no such prediction.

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
