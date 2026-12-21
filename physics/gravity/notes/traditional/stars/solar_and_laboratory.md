# Can one measurement of falling predict what light will do?

> **[Traditional physics and experiments](../README.md)** · Comparing light with
> falling matter requires a light propagation law and measurements of the
> source.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[The step comparison](../field/falling_probes.md) ·
[Calculation](../../checks/field_tests.py)

A change in how fast physical mechanisms run can explain a clock comparison.
Would that alone account for the travel of light past the Sun?

## First compare two parts of an atom cloud

Hold one part a height $z$ above the other. Near Earth the ratio of the
supported rates in the
[spherical solution](../field/falling_probes.md#one-step-three-experiments) is,
to first order in the weak field and height,

$$
\frac{\sqrt{1-2M/(r+z)}}{\sqrt{1-2M/r}}
\simeq 1+\frac{Mz}{r^2}.
$$

In meters and seconds the increase is $az/c^2$. All we need is the local
acceleration $a$ and the height. With $9.81\ \mathrm{m/s^2}$ the predicted
magnitude is $10.9\times10^{-20}$ per millimeter.

[Bothwell and colleagues](https://arxiv.org/pdf/2109.12238#page=6) resolved a
gradient across a single strontium sample. In their sign convention the
corrected result was $(-9.8\pm2.3)\times10^{-20}$ per millimeter, compared with
the prediction $-10.9\times10^{-20}$. This measures a frequency difference
between physical systems. No reading of the Observer's time ruler was involved.

## A satellite on an ellipse

A second case gives us more height to work with. Two Galileo satellites went
into the wrong orbits. As each goes around the Earth, its height changes by
thousands of kilometers. What should the hydrogen maser aboard it do?

Take the squared distance $S$ from the center of the Earth in square meters. In
the weak, spherical approximation, the varying contribution of **height** to the
accumulated reading in seconds is

$$
\boxed{B=-\frac{1}{2c^2}\frac{dS}{dt}}
$$

up to an offset and a steady drift. The changing **speed** contributes the same
amount again. The slope of a squared distance is all we need. We can even use
[finite differences](../checks/whole_step.md#a-satellite-on-an-ellipse).

To see why, let $U=\mu/R$ be the positive potential inferred from the orbit, $K$
half the squared speed and $E=K-U$. The
[four-radius comparison](../field/small_squares.md#four-radii-and-one-source)
gives a fractional rate change $-U/c^2$ to first order, with $\mu=Mc^2$ when $M$
is in meters. The cost of moving is $-K/c^2$. With the inverse square pull,
twice differentiating $S=\boldsymbol x\cdot\boldsymbol x$ gives

$$
\ddot S=4K-2U=2U+4E.
$$

The energy $E$ is constant in this approximation. Integrate once and remove a
linear drift to get $B$. Since $K-U$ is constant, the two effects have identical
variations. **One such orbit alone cannot tell us how much of that variation to
attribute to each.**

### What did they plot?

Use the
[ESA orbit prediction](https://edc.dgfi.tum.de/pub/slr/cpf_predicts/2016/galileo201/galileo201_cpf_160329_5901.esa)
issued March 30, 2016. On March 31 and April 1, for GSAT0201, $B$ predicts a
swing of **372.38 nanoseconds**. The 288 gold points in
[Delva et al., Figure 4](https://arxiv.org/pdf/1812.03711#page=4) give **372.31
nanoseconds**. Remove an offset and a steady drift each day. The root mean
square difference is 0.090 nanoseconds with no adjustment to the size or phase
of the signal.

So the **plot** has the scale of the height term alone. The full variation would
be about 745 nanoseconds from bottom to top. This agrees in scale with the
roughly 370 nanoseconds **from the middle to a peak** for the combined
correction in [Herrmann et al.](https://arxiv.org/abs/1812.09161). We don't have
the processing steps for each dot. The plot is already a reduction of the radio
observations. Neither the graph nor the orbit prediction is a new measurement of
the pull.

### What did the longer experiments test?

Allow a fractional error in the height effect, keeping the speed effect fixed.
[Delva et al.](https://arxiv.org/abs/1812.03711) obtained
$(0.19\pm2.48)\times10^{-5}$.
[Herrmann et al.](https://arxiv.org/abs/1812.09161) obtained
$(4.5\pm3.1)\times10^{-5}$ for that choice and $(2.2\pm1.6)\times10^{-5}$ when
varying the combined correction instead. Our leading coefficients predict zero
for each fractional error. The two analyses share satellite observations. We
don't average them.

The fits depend on the orbit solutions, signal transfer and the allowance for
magnetic fields, temperature and other disturbances. At that precision even
Earth's departure from a sphere matters. Our two-day calculation doesn't
reproduce those fits. It checks the size and shape of the part of the signal
shown in the graph.

## Now send light past a source

Keep only the change of internal rates in a static comparison. Give supported
instruments the rate $1-M/R$, keep the spatial part $Q=I$, set $w=0$ and take
light to be the limiting step. The corresponding travel time along an element
$dl$ in that drawing is approximately $(1+M/R)\,dl$.

Compare this with the full [spherical solution](../field/ten_velocities.md). In
the static form put $r=R(1+M/(2R))^2$. To first order in $M/R$ we get

$$
g_{\mu\nu}\,dX^\mu dX^\nu
\simeq -(1-2M/R)dt^2+(1+2M/R)\,dl^2,
\qquad dl^2=dR^2+R^2d\Omega^2.
$$

For light the left side vanishes. Consequently

$$
dt\simeq (1+2M/R)\,dl.
$$

**The excess is twice as large.** Both calculations agree about the local rate
of the supported atom. They disagree about light. In the original falling
coordinates this extra effect was carried by the motion $w$. It is the complete
comparison that matters.

Write $1+(1+\gamma)M/R$ for the multiplier of $dl$. The first proposal gives
$\gamma=0$ and the full one gives $\gamma=1$. Along a nearly straight ray at
closest distance $b$ we have $R=\sqrt{b^2+l^2}$. For endpoints far from the
source, integrating $M/R$ gives a logarithm. Integrating the sideways slope
gives the bending angle,

$$
\Delta t\simeq(1+\gamma)M\log\frac{4R_1R_2}{b^2},\qquad
|\Delta\theta|\simeq 2(1+\gamma)\frac{M}{b}.
$$

Here $M,R_i,b$ are expressed as light travel times. The first formula is one-way
for endpoints on opposite sides. A return trip has both legs.

| Observation                                                            |         Measured $\gamma-1$ | Rate alone | Full comparison |
| ---------------------------------------------------------------------- | --------------------------: | ---------: | --------------: |
| [Cassini radio tracking](https://arxiv.org/pdf/1403.7377)              |  $(2.1\pm2.3)\times10^{-5}$ |       $-1$ |             $0$ |
| [Radio deflection in a 2009 analysis](https://arxiv.org/pdf/1403.7377) | $(-1.6\pm1.5)\times10^{-4}$ |       $-1$ |             $0$ |

These are published parameter fits summarized by Will. Cassini tracked the
change of the delay through its effect on frequency. It didn't time an isolated
pulse with the approximate logarithm above. The discrepancy for the first
proposal is large enough to **drop the rate-only proposal**. This conclusion
requires the stated light Rule. One could make a different physical hypothesis
about light.

## Get the strength from Mercury's orbit

Use the approximate
[JPL orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html)
$a=0.38709927$ astronomical units, $e=0.20563593$ and
[period](https://ssd.jpl.nasa.gov/planets/phys_par.html) $P=0.2408467$ years.
With [one astronomical unit](https://ssd.jpl.nasa.gov/astro_par.html) equal to
149597870700 meters, take the year to be 365.25 days. The dominant orbital
motion gives the Sun's strength in light seconds,

$$
\beta=\frac{2\pi a}{Pc},\qquad M\simeq\frac{a}{c}\beta^2
\simeq 4.926\ \text{microseconds}.
$$

The same strength fixes the leading advance of the closest point of the orbit.
For example, in the static solution let $u=1/r$ and use light seconds for
distances. Conservation of angular momentum per unit inertia $J$ and energy on
the equatorial geodesic gives

$$
\frac{d^2u}{d\phi^2}+u=\frac{M}{J^2}+3Mu^2.
$$

The constant term gives an ellipse. Substitute $u=(1+e\cos\phi)/p$ with
$p=J^2/M$ into the correction. Its term proportional to $\cos\phi$ is
$6Me\cos\phi/p^2$. To first order the same term on the left comes from replacing
$\phi$ by $(1-3M/p)\phi$ in the ellipse. The advance in turns per orbit is
$3M/p\simeq 3\beta^2/(1-e^2)$.

The result is **42.98 arcseconds per century**. The observed residual after
accounting for ordinary perturbations is about
[43 arcseconds per century](https://arxiv.org/abs/1403.7377). This calculation
is a check of the leading scale. Precision fits need the other planets, the
shape and rotation of the Sun and other corrections. The JPL elements themselves
come from a fitted ephemeris.

## What if the source turns?

A stationary sphere has no spin. A prediction based only on distance to its
center would miss the change when we reverse the source's rotation. In the full
field equation the momentum of the turning source contributes to the mixed time
and space components. In the step comparison these involve $Qw$.

[Gravity Probe B](https://arxiv.org/abs/1105.3456) compared its gyroscopes with
a guide star. Here are the experimenters' predictions under the same continuum
equations and their results, in milliarcseconds per year.

| Component      | Predicted |         Measured |
| -------------- | --------: | ---------------: |
| Geodetic drift | $-6606.1$ | $-6601.8\pm18.3$ |
| Frame dragging |   $-39.2$ |    $-37.2\pm7.2$ |

Setting the second effect to zero would miss the measured drift by over five
quoted errors. We used the team's model of Earth and the satellite through their
published predictions. We have not independently computed its orbit or
instrument response.

[Pulse arrival times in a binary](pulse_and_light.md) ·
[Where the absolute strength enters](../strength/source_strength.md) ·
[Source checks](../verification.md)
