# How fast can the unseen motions be?

> **[Traditional physics and experiments](../README.md)** · The speed limits
> depend on a model of unseen matter and its evolution during expansion.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

Could the missing pull come from things that all travel as fast as light? In the
[proposal for crossing motions](../galaxies/same_speed.md) we can settle one
version of this question using **distances alone**. We don't need to know the
length of the survey ruler or the value of the gravitational constant.

Take the square of each local speed as a fraction of light speed squared.
Average over the universe today, weighting by energy. Count all freely moving
contributions, including visible matter and radiation. Keep a possible constant
background separate.

The [DESI distance measurements](https://arxiv.org/abs/2503.14738) disfavor a
mean of **0.15 or more** in the model below. In terms of uniform pressure this
is $p/\rho\ge0.05$. The test is far too loose to say how cold ordinary galactic
matter is. It does rule out replacing most of the freely carried energy by
streams of light in a homogeneous universe. Light trapped inside massive bound
Collections can behave quite differently on large scales.

## A feature to look for

Divide a set of distances by the distances on a comparison curve. Make three
groups in order of redshift. Under the high-speed hypothesis, with an
appropriate curve, **the middle group cannot fall below both ends**. The graph
shows what happens when we try it.

![Ratios of the observed distances to a comparison curve for a mean squared speed of at least 0.15. The middle value, 28.03, is below both 29.30 and 29.42.](../../figures/middle.svg)

_Figure 1._ The bars show one standard error on each combination. The
combinations share observations and we use their covariance. Each ratio still
has a common unknown scale. The split here is at redshifts 0.510 and 1.321. The
calculation allows for the choice of comparison curve and for inspecting ten
splits.

## Why movement affects expansion

Follow a fixed expanding volume. The internal rest energy of each free object
stays fixed. Its local momentum falls inversely with the scale factor $a$. A
rapidly moving population loses appreciable energy as the volume expands. An
almost stationary population keeps nearly all of it. This was enough to make
[two initially identical expansion readings](../galaxies/keeping_motion.md#could-gravity-itself-remove-the-ambiguity)
diverge later.

Write $t=1+z=1/a$ with $a=1$ today. Here $t$ is a redshift variable. Let $u$ be
a squared speed today, $0\le u\le1$. A fraction of the energy carried today at
that speed contributes to the density at redshift $z$ in the ratio

$$
t^3 \sqrt{1-u+u t^2}.
$$

The cubic factor counts objects per volume. The square root is the energy change
for each. This is the
[collisionless gas calculation](https://arxiv.org/abs/1405.2173) written in
present energy fractions. It includes a term proportional to $t^4$ for
radiation.

Use the [expansion equation](expansion.md) for a spatially flat, homogeneous,
isotropic universe. Allow a constant background of either sign, any amount of
freely moving matter and **any positive distribution of speeds** conserved in
the sense above. Assume this description of the mean is adequate for the
redshift range in use, with negligible energy exchange, creation and
destruction. Ordinary cold populations may be included as $u=0$. Then

$$
H^2=A+B\left\langle t^3\sqrt{1-u+u t^2}\right\rangle,\qquad B>0.
$$

The brackets denote a normalized average over the present energies. Neither $A$
nor $B$ needs a numerical value.

## Compare against the slowest change of shape

Suppose $\langle u\rangle\ge s$. Plot $H^2$ against

$$
x_s=t^3(1-s+s t)-1.
$$

**The slope cannot decrease** going back to larger redshift. The limiting
straight line is attained by placing fraction $s$ of today's energy in radiation
and the rest at rest. No choice of other speeds with the stated mean can bend
the curve the other way.

Here is the calculation. Put $d=1-u+ut^2$ and

$$
j(t,u)=\frac{3(1-u)+4ut^2}{\sqrt d},\qquad
J(t)=\langle j(t,u)\rangle,\qquad L(t)=3(1-s)+4st.
$$

Differentiate both axes in $t$ and cancel $t^2$. The slope is $BJ/L$. Its
derivative has the sign of $N=J'L-4sJ$. At $t=1$, $J=3+\langle u\rangle$ and
$J'=\langle u(5-u)\rangle\ge 4\langle u\rangle$, so
$N(1)\ge12(\langle u\rangle-s)\ge0$. Also

$$
N'=LJ'',\qquad
\frac{\partial^2 j}{\partial t^2}
=\frac{u(1-u)[5(1-u)+2ut^2]}{d^{5/2}}\ge0.
$$

This proves the claim for every mixture. At the other extreme, $J/t$ cannot
increase, since

$$
\frac{\partial (j/t)}{\partial t}=
-\frac{(1-u)[3(1-u)+2ut^2]}{t^2d^{3/2}}\le0.
$$

Thus $H^2$ has **nonincreasing** slope against $t^4-1$. We use this second
result to [compare the acoustic ruler with nearby stars](nearby_ruler.md).

## Convert the first result to observed distances

Use the survey quantities $Y=c/(Hr_d)$ and $X=\int_0^z Y\,dz$. The square of the
inverse radial distance $g=Y^{-2}$ has the same shape as $H^2$. For any
$\omega\ge0$ compare with

$$
Y_*=(1+\omega x_s)^{-1/2}.
$$

If $Y/Y_*$ is at least $k>0$ at two redshifts then $k^2g\le1+\omega x_s$ at
both. The left side is convex in $x_s$ and the right side a line. So the
inequality holds **everywhere in between**. This is the reason the middle cannot
dip.

The same test works for averages. For a redshift interval take the ratio of the
increments of $X$ and $X_*$. This is a weighted mean of $Y/Y_*$ within that
interval. The low-redshift measurement $[zX^2Y]^{1/3}$ also gives a ratio
between the smallest and largest values on the interval from zero to that point.
Any fixed positive sum within a group, divided by the same sum for the
comparison curve, has this property. Take one point in each outer group which
reaches at least the group's ratio. The entire middle must reach at least the
smaller of those two ratios.

## What the survey says

For the split in Figure 1 take the low group to contain the volume distance at
0.295 and $X$ at 0.510. The middle uses the increment of $X$ to 1.321 and the
four radial distances from 0.510 through 1.321. The high group uses the
increment to 2.330 and the remaining two radial distances. Use nonnegative
weights based on a common reference and the survey covariance. For $s=0.15$ and
$\omega=0.21845$, the end ratios exceed the middle by 3.95 standard errors on
both sides.

Repeat for all ten choices of two distinct boundaries before the last redshift.
For each split choose the comparison slope to make the two discrepancies equally
strong. The [statistical check](../checks/free_expansion.md#testing-the-middle)
explains why this continuous choice and both ends together cost at most two
one-sided tails per split.

| Hypothesis about the present mean squared speed | Largest common discrepancy | Upper bound on the Gaussian tail across the ten splits |
| ----------------------------------------------- | -------------------------: | -----------------------------------------------------: |
| At least 0, including completely cold matter    |                       2.67 |                                                  0.076 |
| At least 0.05                                   |                       3.25 |                                                  0.012 |
| At least 0.10                                   |                       3.73 |                                                0.00193 |
| At least 0.15                                   |                       4.14 |                                                0.00035 |
| At least 0.25                                   |                       5.29 |                                    $1.26\times10^{-6}$ |
| All light-speed                                 |                       9.56 |                                   $1.22\times10^{-20}$ |

These are tests of nested hypotheses under the released Gaussian likelihood. The
far tails describe that approximation. Systematic errors and the choices made in
developing the test limit the interpretation of very small numbers. With equal
weights after normalizing the inputs, the bound for 0.15 becomes 0.0102 and the
all-light case still gives less than $2.5\times10^{-8}$.

For a check with specific speed distributions, fit only a common scale and the
relative amount of material versus constant background in the two-population
limiting model. With all matter at rest the squared error is 10.27 for eleven
degrees of freedom. With 15% of the energy in radiation it is 30.24. With all
radiation it is 150.87. These particular fits would leave open the possibility
of a better distribution at intermediate speeds. The middle test covers that
possibility.

This measures the behavior of the whole gravitating population. It gives no
inventory of what the missing component consists of. A direct constraint on that
component alone would require an independent way to separate its contribution to
the total.

[Data and calculations](../checks/free_expansion.md) ·
[Verification](../verification.md#expansion-with-arbitrary-speeds)
