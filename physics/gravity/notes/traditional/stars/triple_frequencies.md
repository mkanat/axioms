# Which pulses arrive late?

> **[Traditional physics and experiments](../README.md)** · The delay is
> inferred through a model of orbital frequencies and the measured pulses.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[Three falling stars](three_falling_stars.md) ·
[Numerical check](../checks/triple.md)

## What we can read from the two big signals

Treat the orbits as coplanar circles. Call their angular frequencies $n$ and $b$
and put $z=b/n$. Use phases $I,O$ for the pulsar around the inner center and for
that center around the common center, respectively. Positive displacement away
from us gives positive delay. The two largest sines give $x_i=1.21754$ s and
$x_o=74.633$ s. The fitted periods are 1.629426 and 327.219 days. These are
effective frequencies and projected amplitudes over the observations. They
differ slightly from the parameters of two Kepler orbits tangent to the motion
at one epoch.

Use the [optical ratio](https://arxiv.org/abs/1402.0407) of inner white dwarf to
pulsar mass, $q=0.1364\pm0.0015$. Its determination also uses the inner velocity
of the pulsar from timing. Let $\eta=q/(1+q)$ and let $\lambda$ be the outer
white dwarf's fraction of all three masses. Write $a$ for the inner separation,
$R$ for the distance between inner center and outer star, and $i$ for the
inclination.

$$
x_i=\eta a\sin i/c,\quad x_o=\lambda R\sin i/c,\quad
d=\frac aR,\quad d^3=(1-\lambda)z^2.
$$

The last equation divides the two circular orbit equations for the inverse
square. Eliminate $d$ to get

$$
\lambda^3=(1-\lambda)(\eta x_o/x_i)^3 z^2 .
$$

There is exactly one root between zero and one. We get $\lambda=0.199$ and
$d\simeq0.0271$. The outer acceleration of the pair's center has magnitude $g$
satisfying $g\sin i/c=b^2x_o$. We can now compare the periodic changes in pull
without knowing a mass, distance or inclination separately.

## How the inner orbit answers a push

Use radial and tangential axes rotating at $n$. The radial axis $e$ points from
the inner white dwarf to the pulsar. Set $\psi=I-O$. Suppose the additional
relative acceleration has components

$$
g(F\cos k\psi,\ G_t\sin k\psi).
$$

Take displacements $(g/n^2)(X\cos k\psi,Y\sin k\psi)$ with $w=k(1-z)$.
Differentiating the rotating axes gives the two terms proportional to $2w$. The
inner radial force changes by $+2n^2$ times the radial displacement, and
rotation adds one more $n^2$. Thus

$$
-(w^2+3)X-2wY=F,\qquad
-w^2Y-2wX=G_t.
$$

Discard free oscillations, which belong to the starting orbit. For the forced
motion

$$
X=\frac{F-2G_t/w}{1-w^2},\qquad
Y=-\frac{G_t}{w^2}-\frac{2X}{w}.
$$

The projection is proportional to $X\cos(k\psi)\sin I+Y\sin(k\psi)\cos I$. The
two sine amplitudes, in seconds of pulse delay, are therefore

$$
C_\pm=\eta x_o z^2\,\frac{X\pm Y}{2}
\qquad\text{at phases}\qquad I\pm k\psi .
$$

At $k=1$ the lower signal falls right on the outer orbit. The upper one is at
$2I-O$. The denominator $1-w^2$ is small. This explains both the sensitivity and
the danger of neglecting other contributions there.

## What pushes the two stars differently?

The direction from the inner center to the outer white dwarf is
$u=(-\cos\psi,\sin\psi)$ in the rotating frame. Giving the pulsar an extra
fraction $\Delta$ of this pull produces $k=1$, $F=-\Delta$, $G_t=\Delta$ at
leading order. Then

$$
C_+=\frac{3\eta x_o z^2}{2(1-z)^2[1-(1-z)^2]}\,\Delta.
$$

At a part per million this gives $33.88$ ns. Using the projected axes and
periods in [Archibald et al.](https://arxiv.org/abs/1807.02059) gives $33.89$
ns. The authors' numerical timing calculation also adjusts other parameters.

Now set $\Delta=0$. A star at $sR e$ from the inner center feels, in units of
$g$, the acceleration

$$
\frac{u-se}{|u-se|^3}
=u+(3h u-e)s+
\left[\frac{15h^2-3}{2}u-3h e\right]s^2+\cdots,\qquad h=u\cdot e.
$$

Subtract the answer at $s=-(1-\eta)d$ from that at $s=\eta d$. The term linear
in $s$ brings in $d$. The next brings in $(2\eta-1)d^2$. That second change
would vanish for equal inner masses. Put $B=(2\eta-1)d^2/8$. Apart from a steady
radial term, the result is

| Order  | $k$ |    $F$ |   $G_t$ | $C_+$ in µs | $C_-$ in µs |
| ------ | --: | -----: | ------: | ----------: | ----------: |
| First  |   2 | $3d/2$ | $-3d/2$ |       1.154 |      −7.265 |
| Second |   1 |  $-9B$ |    $3B$ |     −11.798 |      35.207 |
| Second |   3 | $-15B$ |   $15B$ |      0.0049 |      −0.054 |

These are the leading external forcing terms evaluated on the circles. Harmonics
of the inner orbit, eccentricity of the outer orbit, changes of the axes,
changes of the orbital rates, the pulsar mechanism and radio propagation can
contribute at the same frequencies. Iterating the first perturbation can matter
too.

## A check that fails

Take the lower signal of the first row. Its phase is $2O-I$, so the predicted
coefficient of $\sin(I-2O)$ is **positive** 7.265 µs. The fit gives
$5.410\pm0.026$ µs and a cosine of $1.410\pm0.025$ µs. Changing the optical
ratio by one error moves the prediction by only 0.065 µs. The circular
calculation fails here. It can't be used to measure a small violation by
subtracting its prediction from an observed amplitude.

We can check this particular failure against the full calculation. Fit the same
harmonics to the difference between the observed and calculated delays. The
remaining sine and cosine are $-0.019$ and $-0.019$ µs. The
[integration](../checks/triple.md) accounts for the missing signal to
approximately the measurement precision. Its initial conditions were fitted
using these observations.

[Back to the measurements](three_falling_stars.md)
