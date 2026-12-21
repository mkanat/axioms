# Why does the disturbance travel on a sphere?

> **[Proposed Rules](README.md)** · The spherical response is a mathematical
> consequence of the proposed update and conditions on its spatial distribution.

[Gravity](../../README.md) ·
[Which Change reaches us?](../topics/propagation.md)

[The experiment with three marks](three_marks.md) ·
[Finite constructions](carrying_a_change.md) · [Checks](checks/three_marks.md)

We will use a drawing to find out what one proposed Rule demands. We can talk
about the share reaching a region without specifying an Entity at each point in
it. Whether the Observer can implement the result with the points actually
available is a separate [construction problem](carrying_a_change.md).

## What we put in

Let $Y_n$ denote the readings at mark $n$ in $d$ spatial directions. Require

$$
Y_{n+1}+Y_{n-1}=A Y_n .
$$

The midpoint is $A Y_n/2$. In empty, uniform surroundings take $A$ linear,
unchanging from mark to mark and the same after every translation. It must
double a constant. This is the proposal to reflect the previous reading through
a comparison of present readings. Neither a sign restriction on $A$ nor a
particular formula for it is assumed.

For the drawing use convolution. A pattern $U$ acts by making translated copies.
On a trial function $f$ it gives $(U f)(x)=\int f(x-z)\,dU(z)$. Products mean
applying two such operations. We allow a finite number of derivatives of
bounded-range patterns as well. This lets us use signed **differences** of
readings. These operations commute, and their effects on a spatial sinusoid are
continuous functions of its wave vector. An impulse response that gives ordinary
nonnegative shares will be a measure.

Start with $Y_0=0$. Let $K_n$ send the initial change of step to $Y_n$.
Normalize $K_1$ to have total one. Its shape is unknown. Uniform steps repeat,
so $K_n$ has total $n$. Assume

$$
K_j=jD_j\mu,\qquad j=1,2,3,
$$

where $\mu$ is a nonnegative distribution of total one and $D_j$ multiplies
every displacement by $j$, preserving its share. Assume a finite fourth moment,
zero mean, and equal mean squares along every unit direction. Write $s>0$ for
the mean squared **length**. These assumptions apply to the response to a change
of step. A pattern of actual readings can have either sign.

## The three-mark test

Use the recurrence twice. $K_2=A K_1$ and $K_3+K_1=A K_2$. Commuting the
operations gives

$$
K_3 K_1+K_1^2=K_2^2.
$$

Take two displacements $X,Z$ with the same shares $\mu$. Weight every pair by
the product of the two shares. We'll write $E$ for an average over those pairs.
For any test $f$ with finite averages,

$$
3E f(3X+Z)+E f(X+Z)=4E f(2X+2Z).
$$

This is the equation for the actual pattern of readings. Choosing a different
$f$ just counts that same pattern in a different way.

### Count fourth powers

Put $m=E|X|^4$. Equal mean squares in all directions give
$E(X_i X_j)=s\delta_{ij}/d$. To see the cross terms vanish, compare the squares
along the sum and difference of two perpendicular unit directions. Consequently
$E(X\cdot Z)^2=s^2/d$.

By expanding the square of $a^2|X|^2+2ab X\cdot Z+b^2|Z|^2$ we obtain

$$
E|aX+bZ|^4=(a^4+b^4)m+2a^2b^2(1+2/d)s^2 .
$$

Terms linear in a lone $X$ or $Z$ vanish by centering. Insert $(a,b)$ equal to
$(3,1),(1,1),(2,2)$ in turn. The fourth-power test says

$$
120m=72(1+2/d)s^2,\qquad
m-s^2=\frac{2(3-d)}{5d}s^2.
$$

For three directions, $E(|X|^2-s)^2=0$. Nonnegative shares force $|X|=\sqrt{s}$
except for a set of zero share. Call the distance $u=\sqrt{s}$ and use it as a
unit. No particular physical length has been chosen.

### Even the angular distribution is fixed

Take a unit vector $e$. Form $f(t)=E\exp(it e\cdot X)$ in the new units. This is
just a device to collect the moments of one projection. Its power series
converges everywhere because that projection lies between $-1$ and $1$. The test
gives

$$
3f(3t)f(t)+f(t)^2=4f(2t)^2.
$$

We know $f(0)=1$, $f'(0)=0$ and $f''(0)=-1/3$. At each degree $k\ge3$ the
coefficient multiplying the unknown term of $f$ is

$$
3^{k+1}+5-2^{k+3}.
$$

It is positive at three and stays positive since $3^{k+1}$ already exceeds
$2^{k+3}$. The lower terms determine every remaining one.

Try $f(t)=\sin(t)/t$, taking its value at zero by continuity. It has the
required first terms and satisfies the equation because
$\sin(3t)\sin(t)+\sin^2(t)=\sin^2(2t)$. It is therefore the only answer.

This is the transform of a uniform projection on $[-1,1]$. The uniform surface
distribution on the unit sphere gives that projection along every axis, since
equal-height belts have equal area. Agreement of all directional moments gives
agreement on all polynomials by expanding the powers of $e\cdot X$. Polynomials
approximate continuous functions on the sphere, so the distributions agree. We
used isotropy only for the second moments.

## What acts on the present reading?

For a spatial sinusoid of wave vector $\boldsymbol k$, write
$q=|\boldsymbol k|$. Then $K_1$ acts by $\sin q/q$ and $K_2$ by $\sin(2q)/q$.
Their ratio gives

$$
A(q)=2\cos q,\qquad K_n(q)=\frac{\sin(nq)}{q}.
$$

The first identity extends across all the zeros by continuity. The second
follows for every whole $n$ by the recurrence, with $K_n(0)=n$. A pattern that
stretches through the third reading must therefore keep stretching.

This also checks existence. The average of a function over the sphere of radius
$n$ multiplied by $n$ has precisely this action. Twice the derivative of that
expression with respect to radius at radius one gives $A$ on smooth inputs. The
derivative concerns neighboring **spatial** readings. The
[finite version](carrying_a_change.md) needs no differentiation of observations
for polynomial data.

The usual three-dimensional wave equation has this same response to an initial
velocity. Compare [Beceanu and Soffer](https://arxiv.org/abs/1605.07713) and
[Ivrii's presentation of Kirchhoff's formula](https://www.math.toronto.edu/ivrii/PDE-textbook/Chapter9/S9.1.html).
Our input here was the mark recurrence and its behavior on changing scale.
Positivity in the first three dimensions and the spherical response in three are
familiar properties of that equation.

## A steady input

We still have to specify how to turn a change of step into a continuous supply
of changes. To avoid assuming any answer between marks, take a fresh experiment.
Start at zero and turn on a fixed input $J$ at every mark. Release from rest by
taking equal readings one mark before and after zero in the centered recurrence.
Equivalently use a half input for the first update from a quiet past.

$$
H_0=0,\qquad H_1=J/2,\qquad H_{n+1}+H_{n-1}=A H_n+J.
$$

Normalize the total of $J$ to one. Then the total of $H_n$ is $n^2/2$. Assume
the **shares** of this response also double their distances between the first
and second readings, $H_2=4D_2 H_1$. Let $j(q)$ be the multiplier of $J$ along
any chosen direction, continuous at zero. The first two steps give

$$
2j(2q)=(1+\cos q)j(q),\qquad j(0)=1.
$$

Apply this at $q/2,q/4,\ldots$. Each step multiplies by a squared cosine. Using
$\sin(2x)=2\sin x\cos x$ repeatedly gives

$$
j(q)=\left(\frac{\sin(q/2)}{q/2}\right)^2,\qquad
H_n(q)=\frac{1-\cos(nq)}{q^2}.
$$

The second formula follows by substitution with $H_n(0)=n^2/2$. In particular
$H_n=(n^2/2)D_n J$. The square in $j$ means **two copies**. To form $D_n J$ add
two independent displacements drawn from the one-mark pattern stretched to
radius $n/2$. This is the distribution of the midpoint of two ends at radius
$n$. The physical clock has advanced $n$ whole marks.

There is an independent check. Eliminate $A$ between the held readings to get
$H_3 H_1=(H_2-H_1)^2$. If the first three normalized patterns stretch, then

$$
9j(3q)j(q)=(4j(2q)-j(q))^2.
$$

The coefficient of the unknown term at each degree $k\ge3$ is three times the
one in the free test. Given bounded range and the same first three Taylor
coefficients, this test alone selects the same held pattern.
[Exact fraction checks](checks/three_marks.md) reconstruct both sequences.

## The amount per unit volume

The squared radius of the midpoint is uniform from $0$ to $n^2$ as
[shown in the drawing](three_marks.md#keep-the-source-there). Return to
arbitrary length units and put in a total source $b$. The response in a layer
$a<r<c<nu$ is

$$
\frac{bn^2}{2}\frac{c^2-a^2}{n^2 u^2}
=\frac{b(c^2-a^2)}{2u^2}.
$$

Divide by the volume $4\pi(c^3-a^3)/3$. Taking $a,c$ to $r$ gives

$$
\boxed{Y_n(r)=\frac{b}{4\pi u^2 r},\qquad 0<r<nu.}
$$

Beyond $nu$ the response is zero. The calculation with regions cannot fix the
value on the front itself. The center of a point source also needs separate
treatment.

## Could we have guessed differently?

Yes. Before a free change starts, spread its input over a small fixed ball.
Carry every copy by the same $A$. The three-mark identity still holds and the
response remains nonnegative. The variance of each position now includes the
same extra variance from the initial ball at every reading. The normalized
patterns no longer stretch exactly.

Nor is the held scaling automatic. With the derived $A$ but an arbitrary input
$J$, the solution in each mode away from zeros of $1-\cos q$ is
$j(q)(1-\cos(nq))/(2(1-\cos q))$. Its shape can differ considerably. The two
stretching hypotheses and the identification of the physical source must be
justified or tested separately. A measurement of a static pull alone cannot
verify those hypotheses.
