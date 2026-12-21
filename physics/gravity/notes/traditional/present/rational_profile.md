# Joining the potential, pull and stretch

> **[Traditional physics and experiments](../README.md)** · The interpolation
> targets a prescribed potential and its derivatives. The wheel supplies a
> resolution test.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

[Double the side and double the diagonal](doubling_the_diagonal.md) ·
[Proofs and calculations](../checks/stretch.md)

## What fixes the formula?

Let $0<a<b$ be the chosen ends and $x=r^2$. Seek a potential per unit strength
$Y(x)=P(x)/Q(x)$ with $Q$ nonzero throughout the interval. We want the value and
first two radial derivatives to match those of $1/r$ at both ends. The
polynomial

$$
Q(r^2)-rP(r^2)
$$

must therefore have triple zeros at $a$ and $b$. It can't be identically zero,
since its even and odd parts come from different polynomials and $Q$ is nonzero.
At the least possible degree, six, it has to be proportional to
$(r-a)^3(r-b)^3$. Take the leading coefficient as one since both $P,Q$ will be
divided by it. Replace $r$ with $-r$ to get the other identity,

$$
Q-rP=(r-a)^3(r-b)^3,\qquad Q+rP=(r+a)^3(r+b)^3 .
$$

Putting $A=x+ab$ and $B=a+b$, the even and odd parts give

$$
Q=A(A^2+3B^2x),\qquad P=B(3A^2+B^2x).
$$

So $Q$ is positive. This proves existence and uniqueness **for this degree
criterion**. It doesn't derive the use of polynomials or the choice of radii
from Similarity.

The force at release has inward magnitude $-2rY'(x)$ per unit strength. Its
fraction of the radius is a rational function of $x$. For the unit diagonal use
$a=1,b=2,x=2$. We get $Y=99/140$ and $-2Y'=99/280$.

## Which way does the pull change?

Here we use the smooth extension to compare the ordering at all rational
squares. Define

$$
\alpha=\frac{r-a}{r+a},\qquad
\beta=\frac{b-r}{b+r},\qquad
u=\alpha\beta,\qquad F=rY=\frac{1+u^3}{1-u^3}.
$$

On $[n,n+1]$ with integer $n\ge1$, both $\alpha,\beta$ lie between 0 and
$1/(2n+1)$. The numerator $(r-n)(n+1-r)$ of $u$ is at most $1/4$, so
$0\le u\le1/(16n^2)$. On $[1/(n+1),1/n]$ replace $r$ by $1/r$ to exchange
$\alpha$ and $\beta$. The bounds are unchanged.

Write $L=r\,d/dr$. Directly differentiating the two ratios gives
$L\alpha=(1-\alpha^2)/2$ and $L\beta=-(1-\beta^2)/2$. Thus

$$
Lu=\frac{(\beta-\alpha)(1+u)}2,\qquad
L^2u=-\frac{(1+u)(1-\alpha^2-\beta^2+\alpha\beta)}2.
$$

These give $|Lu|\le1/(3n)$ and $|L^2u|\le1$. For the rational function of $u$
defining $F$ we have

$$
0\le F-1\le3u^3,\quad
F_u=\frac{6u^2}{(1-u^3)^2}\le7u^2,\quad
F_{uu}=\frac{12u(1+2u^3)}{(1-u^3)^3}\le13u.
$$

Let $\eta$ be the ratio of the new pull to $1/r^2$, and $D$ the spatial
Laplacian of the potential multiplied by $r^3$. Differentiating $Y=F/r$ as a
function of radius gives

$$
\eta=F-LF,\qquad D=L^2F-LF .
$$

Combine the inequalities,

$$
\begin{aligned}
|\eta-1| &\le \frac{3}{4096n^6}+\frac{7}{768n^5}
<\frac1{100n^5},\\
|D| &\le \frac{13}{144n^4}+\frac7{256n^4}+\frac7{768n^5}
<\frac{13}{100n^4}.
\end{aligned}
$$

Consequently $\eta>0$ and $r^3 d^2Y/dr^2=D+2\eta>0$. The pull is inward and
decreases strictly. The values and first two derivatives agree at all joins. The
same order therefore holds across different intervals.

## What does the empty-space test see?

For the weak static comparison $h_{ij}=2M Y\delta_{ij}$ in signal units the
[spatial sum](../field/small_squares.md#which-part-of-the-signal-can-change-the-sum)
is proportional to the Laplacian $6Y'(x)+4xY''(x)$. At $x=2$ this is $-9/9800$.
The integral of the Laplacian over a complete spherical shell from $a$ to $b$ is
the difference in the fluxes $4\pi r^2 dY/dr$ at the two ends. Both equal
$-4\pi$. So the integral vanishes even though the local test fails.

Demanding only nonnegative extra source in the layer wouldn't help. An error of
one sign everywhere with zero integral would have to be zero. Zero Laplacian
would make $r^2 dY/dr$ constant throughout. Either end value and slope would
then recover $1/r$ exactly.

## Could the turning wheel tell?

The first bound above is especially useful far from one ruler unit. Near one
unit we can sharpen it without knowing how large that unit is. We have
$\alpha+\beta=(1+u)/(2n+1)$, so

$$
0\le(\beta-\alpha)^2\le(1+u)^2/9-4u .
$$

Together with $0\le u\le1/16$ this gives $u<0.03$. Bounding $F-1$ and $|LF|$ on
[100 short intervals](../checks/stretch.md#bound-every-radius) gives

$$
\boxed{|\eta-1|<0.0003\quad\text{at every separation}.}
$$

We can't just multiply this by the
[signal of the turning wheel](../laboratory/five_gaps.md). The signal is a sum
with both signs. Bound the change with the sum of absolute contributions
instead. For the same idealized wafer and support geometry, the
[torque calculation](../checks/stretch.md#apply-the-bound-to-the-wheel) gives
the following conservative envelopes. The integration of the geometry is
numerical.

| Gap in mm | Maximum fractional change of the modeled torque |
| --------: | ----------------------------------------------: |
|     0.654 |                                          0.161% |
|     0.854 |                                          0.167% |
|     1.054 |                                          0.181% |
|     1.354 |                                          0.211% |
|     1.554 |                                          0.238% |

Allow the common strength to vary and use the
[error multiplier test](../laboratory/five_gaps.md#what-if-the-first-reading-was-high-or-low).
The multiplier for the inverse square is 0.940. Even allowing the corrections to
vary independently within these bounds at the five gaps, we get between 0.914
and 0.966. The data reported by
[An and colleagues](https://doi.org/10.1038/s41467-026-78187-4) don't select
between the formulas on this test.

The calculation treats each bit of silicon as contributing in proportion to its
volume, as in the earlier wheel model. We integrated the smooth extension of the
rational expression over the modeled solids. The pointwise correction bound
itself applies also to finite sums on rationally prepared points.

[How the numbers were checked](../checks/stretch.md)
