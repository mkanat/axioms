# One source strength for a star and two kinds of ray

> **[Traditional physics and experiments](../README.md)** · The comparison uses
> a stellar orbit and propagation laws for the rays.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[Results](orbit_to_shadow.md) · [Code and checks](../checks/stellar.md)

## The capture boundary

Take the [spherical solution](../field/ten_velocities.md). Use static labels,
take $c=1$, and let $F=1-2M/r$. $M$ is a length or a light travel duration. Work
in the plane of a ray. Its conserved energy and angular momentum are $E=F\dot t$
and $J=r^2\dot\phi$. Here the dot is a derivative along an affinely
parameterized ray. The limiting step obeys

$$
\dot r^2=E^2-J^2\frac{F}{r^2}.
$$

For an incoming ray from far away, $b=|J/E|$ is the impact parameter. The ray
turns around if $b^2 F/r^2$ reaches one on the way in and has nonzero slope
there. The maximum of $F/r^2$ outside $2M$ occurs at $3M$, since its derivative
is $2(3M-r)/r^4$. The maximum is $1/(27M^2)$.

Thus $b=3\sqrt3 M$ separates the rays that turn back from those that can fall
in. Assume the central object absorbs them. A distant observer at $D$ measures a
diameter of $6\sqrt3 M/D$ radians to leading order. The exact sine of the
angular radius is $b\sqrt{F(D)}/D$ for a static observer. No mass conversion
appears.

## The star

The same argument for the star gives

$$
\dot r^2=\mathcal E^2-F(1+J^2/r^2),\qquad
\dot t=\mathcal E/F,\qquad \dot\phi=J/r^2.
$$

Dots now refer to the reading of an ideal mechanism moving with the star. This
is the stationary
[action Rule](../field/ten_velocities.md#which-step-follows-which). Use the
radii at the two turning points to define $a,e$ by $r_\pm=a(1\pm e)$. Write

$$
\beta^2=M/a,\quad g=\sqrt{1-e^2},\quad p=g^2/\beta^2.
$$

Set the radial derivative to zero at both ends and eliminate the constants,

$$
(J/M)^2=\frac{p^2}{p-3-e^2},\qquad
\mathcal E^2=\frac{(p-2)^2-4e^2}{p(p-3-e^2)}.
$$

Write $r=aq$ with $q=1-e\cos E$ and now use $E$ for the eccentric anomaly. The
fit is far from the limiting $p=6+2e$ for a stable bound orbit. Substitute these
expressions into the radial equation, cancel the common $\sin^2 E$ and use
continuity at the turning points. With $k=(1-4/p-2\beta^2/q)^{-1/2}$ we obtain

$$
\begin{aligned}
\frac{d\phi}{dE}&=\frac{gk}{q},\\
\frac{dt}{dE}&=\frac{a}{\beta}
\frac{q k\sqrt{1-4/p+4g^2/p^2}}{1-2\beta^2/q}.
\end{aligned}
$$

Integrating the first over a turn and subtracting $2\pi$ gives the advance. The
leading expansion is $6\pi/p$ since the integrals of $g/q$ and $g/q^2$ are
$2\pi$ and $2\pi/g^2$. The
[2020 GRAVITY analysis](https://arxiv.org/abs/2004.07187) gave 12.1 arcminutes
as the expectation for its fitted orbit. Here the fit through 2017 gives 11.62.
The orbits are constrained by different data.

The second integral over a turn gives the period. We fit the period, using this
equation to recover $a/\beta$ in days. The other shape and scale parameters are
$e$, the three orientation angles, the epoch of closest approach, the angular
size $\alpha=a/D$ and $\beta c$ in km/s. In particular the fit itself can
determine $M$ in light days, without knowing what material would generate it.

## The light from the star

Call the component of position away from Earth $Z$, the two sky components $X$,
and the harmonic radial coordinate $R=r-M$. Use $R$ as the length of $(X,Z)$. To
first order it equals the isotropic radius in the
[weak light calculation](solar_and_laboratory.md#now-send-light-past-a-source).

For the travel duration to a distant receiver subtract the constant distance to
the center. We retain

$$
\Delta=Z+\frac{|X|^2}{2D}-2M\log\frac{R-Z}{a}.
$$

The first two terms expand the ordinary distance. Integrating $2M/R$ along the
straight ray from the star to the observer adds $2M\log[2D/(R-Z)]$ at leading
order. A constant is already absorbed in the fitted epoch. Solve
$t_{\mathrm{receive}}=t+\Delta(t)$. The sky position to this accuracy is

$$
\frac XD\left(1-\frac ZD+\frac{2M}{R-Z}\right).
$$

The last term follows by differentiating the same light delay with respect to
transverse receiver position. In the log replace $R-Z$ by $R+\hat s\cdot(X,Z)$
for a receiver in direction $\hat s$. A transverse receiver step changes
$\hat s$ by that step divided by $D$.

Two successive emitted cycles are separated in static labels by the emitter's
cycle duration multiplied by $\mathcal E/F$. Their receptions are further
separated by $1+d\Delta/dt$. Thus, up to a constant observer factor very close
to one,

$$
1+z_{\mathrm{line}}=\left(1+\frac{d\Delta}{dt}\right)\frac{\mathcal E}{F}.
$$

We use the corrected line shifts from the data release. The fit absorbs constant
velocity offsets. The test multiplier $s$ scales the excess of
$cz_{\mathrm{line}}$ over $c\,dZ/dt$, leaving the orbit and travel calculation
in place. This is a diagnostic change to the spectrum. No single hypothesis
about the star's mechanism follows from it.

An
[independent numerical check](../checks/stellar.md#checking-the-orbit-and-light)
integrates a different form of the star equation and shoots photons backwards
from the observer. It checks the angle and the frequency at the same emission
events. It doesn't test the camera, the star's atmosphere or the reduction of
timestamps.

## What was estimated?

We used the
[S0-2 release](https://authors.library.caltech.edu/records/sgk8r-c8d85) of
[Do et al.](https://arxiv.org/abs/1907.10731). We included a linear drift and
offset in each sky coordinate, an overall velocity offset and a separate NIRC2
offset. These six plus the eight orbital parameters make fourteen. We do not
count the calibration of the image of the black hole as data in the fit.

The sky measurements can have correlated errors. As in the paper, take the
correlation between observations separated by projected distance $d$ to be
$p_c\exp(-d/L)$ off the diagonal, with ones on the diagonal. Use independent
coordinate blocks and individual velocity errors. Fit $p_c,L$ on the training
data by minimizing weighted squared residuals plus twice the log determinant of
the correlation matrix. Freeze both for the forecast. The other parameter
covariance $V$ comes from the inverse linearized information matrix. This
ignores uncertainty in the error model. With independent sky errors the three
discrepancies for the 19 held-out spectra using all positions become 25.63,
35.79 and 72.56.

For velocity predictions with derivative matrix $J$ and measurement error matrix
$N$, compare the residuals $r$ with

$$
W=N+JVJ^{\mathsf T},\qquad Q=r^{\mathsf T}W^{-1}r.
$$

Using just $N$ treats the orbit as known and badly understates the forecast
uncertainty. A complementary check compares the best joint weighted square with
the training square at the same covariance settings. For linear Gaussian
measurements with fixed covariance their difference has the usual chi-square law
with one degree per added independent coordinate. For example, completing the
square for a proposed parameter change $x$ minimizes
$x^{\mathsf T}V^{-1}x+(r-Jx)^{\mathsf T}N^{-1}(r-Jx)$ at a cost of $Q$. This
also works with correlated new positions if we first condition on the training
measurements. We report the actual nonlinear change and check its scale by
simulation.

The pre-2018 forecast is retrospective. We know the published orbit and start
the optimizer near it. We impose no prior on that starting guess. The instrument
choices, common reference frame and observation schedule benefit from knowledge
of the observing program. In a second exercise we allow the 2018 sky positions
into training before predicting the line shifts. The two exercises are
correlated.

[Results](orbit_to_shadow.md) · [Code](../checks/stellar.md) ·
[Source record](../verification.md#the-star-and-the-shadow)
