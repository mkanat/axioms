# What can we predict from the orbit of the two pulsars?

> **[Traditional physics and experiments](../README.md)** · An orbital fit sets
> the strength used in predicting light travel and pulsar timing.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[The falling probes](../field/falling_probes.md) ·
[Earlier prediction of orbital decay](../early_orbits/orbit_and_shape.md)

Watch a lighthouse going around a companion. Mark the arrival of each flash. The
nearer it is to us, the earlier we receive a flash. Even after allowing for that
changing distance, there are two effects we can look for.

- The lighthouse can complete different fractions of a rotation per tick in
  different parts of the orbit.
- A flash that passes near the companion can take longer to reach us.

We have such a pair of lighthouses. Both stars in the Double Pulsar have been
seen to pulse. The [proposed Rule](../field/ten_velocities.md) lets us predict
**both effects from the orbit**. We can also predict how fast the orbit shrinks.
We won't use the masses inferred by the astronomy team.

## Three numbers for the motion

Use seconds for intervals and the time light takes to cover a distance for
lengths. Let $P$ be the orbital period, $\omega=2\pi/P$, $e$ the eccentricity
and $k$ the extra turn between closest approaches, in turns. Let $x$ be the
projected semimajor axis of star A and $q$ the ratio of B's projected axis to
A's.

At leading order we can read three things from these numbers,

$$
\beta=\sqrt{\frac{k(1-e^2)}{3}},\qquad
X=\frac{1}{1+q},\qquad s=\frac{\omega x}{\beta X}.
$$

$\beta$ is the orbital speed scale as a fraction of the speed of light, $X$ is
B's share of the total inertia and $s$ is the sine of the inclination. The first
relation uses the predicted advance of the orbit. The second uses recoil. The
third projects A's share of the relative orbit onto our line of sight. These are
the leading terms of the
[binary timing equations](https://arxiv.org/pdf/2112.06795#page=14). There is no
need to know the duration of a fundamental tick.

## How much does the star turn?

Use the weak-field limit of the common step comparison in nearly static
coordinates. Write $a$ for the semimajor axis of the relative orbit and $r$ for
the instantaneous separation. The exterior strength of the pair in light seconds
is $\beta^2a=\beta^3/\omega$. The contribution of B at A is $X$ times that
strength divided by $r$. A moves at $X$ times the relative speed.

Expanding the square root in the step comparison, the reduction in the fraction
of a cycle per tick due to the companion and the orbital motion is

$$
\underbrace{X\beta^2\frac{a}{r}}_{\text{companion}}
+\underbrace{\frac{X^2\beta^2}{2}
\left(\frac{2a}{r}-1\right)}_{\text{motion}}.
$$

The second expression uses the speed on the ellipse. A constant rate difference
can be absorbed into the star's fitted spin. Subtract the orbital average to
leave $X(1+X)\beta^2(a/r-1)$. Use the eccentric anomaly $E$, so $r/a=1-e\cos E$
and $\omega\,dt=(1-e\cos E)\,dE$. The extra delay in the rotation record is then

$$
\int X(1+X)\beta^2(a/r-1)\,dt
=\underbrace{\frac{e}{\omega}X(1+X)\beta^2}_{\Gamma}\sin E.
$$

$\Gamma$ is called $\gamma_{\mathrm{E}}$ in the timing paper. This calculation
assumes the same local response for the rotating star as for a small material
mechanism. A star's own strong gravity and steady internal state are included in
its reference behavior. We have not calculated the spin of a neutron star from
the motions of its constituents.

## How long does a flash take?

For the
[triangle calculation and a test with three other pulsars](pulse_shape.md) we
let the strength float. Here the orbit gives us the strength.

The leading excess travel time near B has the logarithmic form
$-2r_{\mathrm{S}}\log\Lambda$, where $\Lambda$ describes which side of the orbit
we see and how nearly B blocks our view. Its detailed form is given in the
[timing analysis](https://arxiv.org/pdf/2112.06795#page=16). The predicted
coefficient called the range is the strength of B in light seconds,

$$
r_{\mathrm{S}}=\frac{X\beta^3}{\omega}.
$$

If we can measure the shape $s$ of that delay especially well, we can even
dispense with $q$. Substitute $X=\omega x/(s\beta)$ to get two direct tests,

$$
\boxed{\frac{s r_{\mathrm{S}}}{x}=\frac{k(1-e^2)}{3}},
\qquad
\boxed{\frac{s\Gamma}{ex}=\sqrt{\frac{k(1-e^2)}{3}}+\frac{\omega x}{s}}.
$$

Every quantity here is dimensionless or appears in a ratio of intervals. The two
summands on the right of the second equation give the separate contributions of
the companion and the motion. These equations are leading-order consequences of
the standard timing formulas. Their value for us is that the absolute strength
has disappeared.

## Use the observations

[Kramer and colleagues in 2006](https://arxiv.org/pdf/astro-ph/0609417#page=21)
measured $q=1.0714\pm0.0011$. The
[16-year timing analysis](https://arxiv.org/pdf/2112.06795#page=20) gives
$P=0.1022515592973$ days, $x=1.415028603$ seconds, $e=0.087777023$ and an
advance of $16.899323$ degrees per year. Multiply the last number by the period
in years and divide by 360 to get $k$.

For the first prediction column, use $q$. For the second, replace $q$ by the
fitted value of $s$. For the last row use the
[leading wave loss](../early_orbits/orbit_and_shape.md#the-equation-we-can-test)
with $X(1-X)$ in place of the count fraction.

| Reading                                            | Using $q$ | Using $s$ |                        From timing |
| -------------------------------------------------- | --------: | --------: | ---------------------------------: |
| Shape $s$                                          |  0.999867 |     Input | $0.999936^{+0.000009}_{-0.000010}$ |
| Ratio $q$                                          |     Input |  1.071543 |                  $1.0714\pm0.0011$ |
| Pulse modulation $\Gamma$ in microseconds          |   384.025 |   383.990 |                  $384.045\pm0.094$ |
| Light delay range $r_{\mathrm{S}}$ in microseconds |     6.152 |     6.151 |                    $6.162\pm0.021$ |
| Period loss in parts per trillion                  |  1.247806 |  1.247801 |              $1.247782\pm0.000079$ |

The first estimate of $s$ is outside the small uncertainty on the measured $s$.
But changing $q$ by its quoted uncertainty changes the prediction by
**0.000531**. It also changes $\Gamma$ by about 0.27 microseconds and
$r_{\mathrm{S}}$ by 0.0033 microseconds. We cannot assign the precision of the
measured $s$ to a prediction made from $q$.

Of the 383.990 microseconds in the second calculation, about **125.015** come
from A's varying speed. Omitting the companion's effect on the physical pulse
rate misses nearly 259 microseconds. The common rate Rule gives the required
size. This comparison has no way to count the Observer's marks independently of
physical instruments.

## Where precision matters

The last measurement accounts for relative motion and estimated spin energy
loss. The higher precision calculation also needs an estimate of A's moment of
inertia. Using the team's estimated spin contribution of $-0.000483$ degrees per
year, and including their next terms for $k$ and projection, we get $383.997$
and $6.1513$ microseconds and a leading orbital loss of $1.247810$ parts per
trillion. The team gives a further correction of $0.0000175$ parts per trillion
to that loss. The reported ratio of the measured loss to the full prediction is
[$0.999963\pm0.000063$](https://arxiv.org/pdf/2112.06795#page=23).

These are checks of relationships between fitted quantities. The older and newer
timing data overlap, and the fitted quantities are correlated. The shape and
range use the adopted light propagation model. The two prediction columns do not
give independent confirmations. We did not refit individual pulse arrival times.

Run `python3 physics/gravity/notes/checks/field_tests.py` from the repository
root for the [calculation](../../checks/field_tests.py), including changes of
one input at a time.
