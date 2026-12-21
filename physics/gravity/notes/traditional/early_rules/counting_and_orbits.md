# Can changes in the count turn an orbit far enough?

> **[Traditional physics and experiments](../README.md)** · A bound on jumps in
> the count is compared with measured binary motion under the stated orbital
> assumptions.

[Gravity](../../../README.md) ·
[Early Rules of attraction](../../topics/early_rules.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

**No, for the Double Pulsar in the model we tested.** The measured direction of
closest approach advances about **17.03 arcseconds per orbit**. With a trillion
ticks per orbit, the following three Rules allow at most **9.42 arcseconds** at
the inferred orbital shape. More ticks make the bound tighter.

- [Counting gaps](../../rules/counting_gaps.md)
- [Taking equal shares of the present line](../../rules/equal_shares.md)
- [Refining earlier comparisons](../../rules/refining_a_step.md)

The
[Planck tick assumption](../../rules/gravity_and_the_present.md#what-happens-at-a-tick)
gives over $10^{47}$ ticks per orbit. The trillion is just a convenient place to
evaluate the bound. We use no Planck length, value of $G$, or conversion from
kilograms to Entities.

**Why stop here?** A slowly turning pair can only take a very small fraction of
its separation at each tick. In these Rules that requires a large count. Once
the count is large enough, the jumps are too small to explain how far the orbit
turns. The calculation allows every jump to help the advance.

## What we assume

Use the
[compact-body approximation](turning_points.md#2-from-two-steps-to-the-next-one).
Each of two isolated groups moves as a unit and we use the same separation for
all pairs between groups. The total Entity count $N$ is fixed and at least two.
Use a fixed clock gap as the spatial unit.

Take one radial cycle from one sampled minimum to the next. The separation rises
to a maximum and falls again. Write $m$ for the smallest radius, $b$ for the
largest and $M$ for the number of ticks. We will test $M\ge 10^{12}$. As in the
[earlier orbital test](turning_points.md#5-comparison-with-the-double-pulsar),
take $b/m\le 5/4$. For refinement assume the retained earlier separations were
also at least $m$. This last assumption matters because the Rule can remember a
closer encounter.

The orbit turns in steps smaller than a right angle, including the steps
adjacent to both minima. Its angle $\Phi$ over the cycle is close to a full
turn, with $3\pi/2<\Phi<7$ radians. Write

$$
e=\frac{b-m}{b+m},\qquad \beta=\Phi-2\pi.
$$

[Kramer et al., Table IV](https://arxiv.org/pdf/2112.06795#page=20) give the
period, timing eccentricity and advance. We take the measured timing
eccentricity $0.087777023$ as the leading estimate of $e$. The two
[eccentricities are distinct](https://arxiv.org/pdf/2112.06795#page=14). This
tests an orbital interpretation of the timing fit.

## How large must the count be?

Let $x_i$ be the relative position, $r_i=|x_i|$ and $c_i$ the fraction
contributed by one Entity. For all three Rules

$$
x_{i+1}-2x_i+x_{i-1}=-N c_i x_i,\qquad
c_i\ge \frac{1}{(r_i+3)^3}.
$$

Indeed the count $n$ is at most $r_i+2$ and the denominator is either $n^3$ or
$n^3+n\le(n+1)^3$. Refinements add nonnegative terms.

The oriented double area $L=x_i\times x_{i+1}$ is constant. Orient the plane to
make it positive. For a step turning through $\theta_i$,
$L=r_i r_{i+1}\sin\theta_i$. One step turns by at most $\Phi/M$. Thus every
step, including the two neighboring steps at the minima, satisfies

$$
\sin\theta_i\le (b/m)^2\Phi/M < 11/M=w.
$$

At the smallest radius both neighbors are at least as far out. Project the
update onto the radius there. For $w<1$ this gives

$$
\frac{2}{(m+3)^3}\le N c_i\le 2-2\sqrt{1-w^2}\le 2w^2,
\qquad m\ge w^{-2/3}-3.
$$

At a trillion ticks the separation is therefore over twenty million gaps.

## How much can a jump do?

Write $\mu_i=r_i^3 c_i$. An exact inverse square gives $\mu_i=1$. Counting gaps
uses $c_i=1/n^3$ and equal shares uses $c_i=1/(n^3+n)$. Since $n\ge r_i$, both
give

$$
1-\frac9m\le\left(\frac{r_i}{r_i+3}\right)^3\le\mu_i\le1.
$$

Refinement starts with the equal share. At age $k\ge1$ the upper estimate of a
recorded separation decreases by at most $2^{-k}$ gaps when $m>1$. The absolute
derivative of $1/(q^3+q)$ for $q\ge m$ is at most $3/m^4$. Thus all the old
records together add at most $3\sum_{k\ge1}2^{-k}/m^4=3/m^4$ to $c_i$.
Multiplying by $r_i^3$ gives at most $3(5/4)^3/m<6/m$. For all three Rules we
have

$$
|\mu_i-1|\le 9/m.
$$

## How far can the orbit turn?

We need a direction that stays nearly fixed under an inverse square. Let $J$
rotate a vector a quarter turn in the direction of motion, and write
$u_i=x_i/r_i$. Use the eccentricity vector

$$
A_i=-\frac L N J(x_i-x_{i-1})-u_i.
$$

Substitution in the update gives an exact difference,

$$
A_{i+1}-A_i=(1-\cos\theta_i)u_i+
\left((\mu_i-1)\frac{L}{r_i^2}
+\frac{r_{i+1}-r_i}{r_i}\sin\theta_i\right)Ju_i.
$$

Add the lengths of these changes over the cycle to get $D$. Use
$1-\cos\theta_i\le w\sin\theta_i$, $L/r_i^2\le (5/4)\sin\theta_i$ and
$\sum |r_{i+1}-r_i|\le 2(b-m)\le m/2$. Hence

$$
D\le (7+1/2)w+\frac54\cdot7\cdot\frac9m.
$$

Write $B=\max |A_i|$. Since $A_i\cdot u_i=p/r_i-1$ with $p=L^2/N$, we have
$(1-B)b\le p\le(1+B)m$, so $B\ge e$.

At either minimum the vector is nearly radial. To see this, the incoming step
projected on $u_i$ is at most $r_i(1-\cos\theta_{i-1})$. The outgoing step
projects to at least $-r_i(1-\cos\theta_i)$. The inward pull makes the incoming
projection at least the outgoing one. Since $r_i\sin\theta\le L/r_i$ on either
side of a minimum, the absolute incoming projection is at most $wL/r_i$. Thus

$$
|A_i\cdot Ju_i|\le w p/r_i\le w(1+B).
$$

Take a vector $A_j$ of length $B$. Its two transverse projections at the
endpoint directions have absolute values summing to at most $D+2w(1+B)$. The
changes from either end to $j$ together cost at most $D$. By the sine
subtraction formula this sum is at least $B|\sin\beta|$. Divide by $B$ and use
$B\ge e>0$. This gives $e|\sin\beta|\le D+2w(1+e)$. Since $e\le1/9$,
substituting the bounds for $D$ and $m$ and rounding upward gives

$$
\boxed{e|\sin\beta|\le 10w+\frac{81}{w^{-2/3}-3},
\qquad w=\frac{11}{M}.}
$$

At $M=10^{12}$ the right side is about $4.01\times10^{-6}$. The Double Pulsar
gives about $7.25\times10^{-6}$ on the left. At the observed advance, even this
loose bound requires $e<0.049$. Increasing the Entity count can only strengthen
the lower bound on $m$.

## Reproducing the comparison

The first evaluation uses the period, eccentricity and advance in Table IV. The
second also uses the
[duration assigned to a Planck tick](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45).

```python
from math import asin, degrees, radians, sin

days = 0.1022515592973
e = 0.087777023
advance = radians(16.899323 * days / 365.25)
print("Measured advance in arcseconds", degrees(advance) * 3600)
for ticks in (10**12, days * 86400 / 5.391247e-44):
    w = 11 / ticks
    minimum = w ** (-2 / 3) - 3
    bound = 10 * w + 81 / minimum
    assert minimum > 1 and bound < e * sin(advance)
    print("Upper bound in arcseconds", degrees(asin(bound / e)) * 3600)
```

[Back to the decisions on all eight Rules](existing_experiments.md#which-rules-are-we-still-pursuing)
