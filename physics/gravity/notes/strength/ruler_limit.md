# Could the first ruler also be the clock gap?

[Gravity](../../README.md) · [Source strength and inertia](README.md)

_Research notes, December 20, 2026_

The [proposed orbital step](../early_orbits/shape_rule.md) lets us compare an
observation of two stars with a measurement on two gold spheres. Together they
rule out one particularly simple proposal.

> Use the first ruler as the gap between successive presents. Let each tick take
> one Planck time. Count every distinct material Entity in the source once, with
> at least one different Entity for each atom.

That combination would make a small gold sphere pull about **sixty quadrillion
times too hard**, or more.

## What speed does one gap per tick represent?

Write $V=h/\tau$ for a gap $h$ per tick of duration $\tau$. The
[orbital turn](../early_orbits/orbit_and_shape.md) measures the ratio of a
characteristic orbital speed to $V$,

$$
\frac{2\pi a}{P V}\simeq\sqrt{\frac{k(1-e^2)}{3}}=0.00208489.
$$

Here $a$ is the semimajor axis of the relative orbit in meters and $P$ is the
period in seconds. The extra turn $k$ is measured in turns per orbit.

The Double Pulsar gives a second way to get at that speed.
[Observers timed both pulsars](https://arxiv.org/pdf/astro-ph/0609417#page=21)
and found the ratio $q=1.0714\pm0.0011$. The
[projected semimajor axis of A](https://arxiv.org/pdf/2112.06795#page=20) in
light-travel seconds is $x_A=1.415028603$. The projected speed scale is

$$
\frac{2\pi a\sin i}{P}
=\frac{2\pi c x_A(1+q)}{P}=0.00208461\,c.
$$

Thus $V\sin i\simeq0.99987\,c$ at the central values. Projection can only make
the orbit look smaller. Even without a tilt measurement, $V$ has to be at least
about the speed of light. The uncertainty from $q$ is about $0.00053\,c$.

We used the interpretation of the timing measurements as projected distances and
an orbital advance. We also assumed that the same lengths and durations can be
compared between the binary and the laboratory. No minimum length or propagation
speed for gravity was assumed.

## How much did the sphere pull?

At rest the proposed step toward a source containing $N_s$ Entities is
$N_s U(h/R)^2$. Divide by the squared tick duration. The acceleration is $K/R^2$
with

$$
K=N_s U V^2.
$$

For the
[gold-sphere scan](../laboratory/gold_spheres.md#what-to-multiply-the-readings-by),
write $H$ for the force amplitude measured at the drive frequency, $z$ for the
source vibration amplitude and $m_t$ for the detector mass. The inverse-square
calculation gives

$$
H(R^2-z^2)^{3/2}=2 z m_t K.
$$

The [fifteen plotted readings](https://arxiv.org/pdf/2611.08619#page=5) give a
weighted mean of about $36.8$ attonewton cubic millimeters on the left, or
$3.68\times10^{-26}$ newton cubic meters. Use
[$z\simeq2.5$ micrometers](https://arxiv.org/pdf/2611.08619#page=2) and
[$m_t\simeq1.26$ milligrams](https://arxiv.org/pdf/2611.08619#page=10). We get
$K\simeq5.8\times10^{-15}$ cubic meters per second squared.

We are measuring the strength here to **test** a proposed ruler. We did not use
the published fit to $G$. This estimate uses the experimenters' force
calibration and the spherical approximation. It attributes the driven response
to the gold source and neglects internal motions, as in the compact-body
calculation. The source axes differ by about three percent. Only orders of
magnitude matter for this test.

## Count even one Entity per atom

Since $V$ is at least about $c$,

$$
N_s U=\frac{K}{V^2}\ \lesssim\ 6.5\times10^{-32}\ \mathrm{m}.
$$

The [source](https://arxiv.org/pdf/2611.08619#page=10) is 86.6 milligrams of
high-purity gold. The [atomic weight of gold](https://ciaaw.org/gold.htm)
corresponds to about 197 grams per mole. With the
[SI definition of a mole](https://www.bipm.org/en/measurement-units/si-defining-constants)
this gives about $2.65\times10^{20}$ atoms. This is a count of atoms in one
sample. The number of Entities within an atom may vary.

If every atom contributes at least one distinct Entity, then

$$
\boxed{U\ \lesssim\ 2.5\times10^{-52}\ \mathrm{m}.}
$$

We have used **no tick duration** to get this far. This bound concerns one
retained ruler. The space construction still lets us halve it.

If the same count also determines an ion's inertia in a magnetic field, an
[individual-ion comparison](counting_ions.md#how-much-could-one-entity-pull)
gives a much smaller upper estimate.

## Now try using the same ruler

Setting $U=h=V\tau$ gives $N_s=K/(V^3\tau)$. For the measured strength and the
minimum count, a common ruler would require a tick no longer than about
$8.2\times10^{-61}$ seconds. With the proposed
[Planck tick of about $5.39\times10^{-44}$ seconds](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45)
we could have **at most about 4,000 Entities** in the whole source. We discard
that combination. The conventional Planck time itself depends on $G$. It enters
only in testing this particular assumption.

Keeping the rulers separate leaves a real ambiguity. Multiply all counts by the
same positive integer and divide $U$ by it. The leading orbital equations and
the steady laboratory pull are unchanged. Choosing $U$ from the measured pull
would calibrate gravity. To predict the pull we still need a way to determine
$N_s U$ independently.

[Reproduce the comparison](../checks/orbit_and_shape.py) ·
[Sources](../verification.md#the-turn-and-shrinkage-of-an-orbit)
