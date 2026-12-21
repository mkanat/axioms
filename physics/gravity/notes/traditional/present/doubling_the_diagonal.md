# Double the side and double the diagonal

> **[Traditional physics and experiments](../README.md)** · A construction test
> for an inverse-square response, followed by a comparison with the silicon
> experiment and the empty-space equation.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

[Which questions can the Observer settle?](../../axioms/rational_questions.md) ·
[Algebra in Lean](../../checks/Stretch.lean)

Start with [one ruler](../../rules/original_ruler.md). Make a unit square. Its
side and diagonal are both available, and their squared lengths are 1 and 2. Let
the source and the probe be at opposite ends of the side in one experiment and
opposite ends of the diagonal in another.

We can avoid letting the Observer start at arbitrary real distances. We can even
promise that every squared distance in these starting drawings is rational. Can
we now have an exact Rule of attraction?

## Just two families of releases

Suppose the release step is a fraction $f(r)$ of the line of length $r$ toward
the source. Keep a record of the starting position. If the squared lengths of
the line, step and remaining separation are $x,s,t$, then

$$
f(r)=\frac{x+s-t}{2x}.
$$

From rational starting data there is
[a permitted history](../../axioms/constructions.md#why-one-change-always-has-a-rational-option)
on which all three numbers stay rational. This includes the old position
measured using an offset Collection. If the fraction has to be the same on all
histories, it has to be rational too.

Try to keep both of the following requirements.

1. **Double the separation.** For the same stationary source, the change of step
   is one quarter as large.
2. **Go far away.** The leading pull is an inverse square of the same nonzero
   strength $M$ whichever family we use.

Apply them just at distances $a,2a,4a,\ldots$ and
$a\sqrt2,2a\sqrt2,4a\sqrt2,\ldots$ for a whole number $a$. We can start as far
from the source as we like. All the starting **squares** are rational. In each
experiment start afresh, with the test body at rest and a steady contribution
from the source.

The length of the step is $r f(r)$. Define the strength inferred from it to be
$r^3 f(r)$. Doubling makes $f$ one eighth as large. The inferred strength
therefore stays exactly the same all the way along either family. If both limits
equal $M$, both starting values have to equal $M$ too. Thus

$$
a^3 f(a)=(a\sqrt2)^3 f(a\sqrt2),\qquad
\frac{f(a)}{f(a\sqrt2)}=2\sqrt2.
$$

A ratio of two nonzero rational numbers can't do this. No value of the absolute
strength can fix it. We used **no arbitrary interval of initial distances** in
this argument.

What fails is the conjunction of these requirements for a literal radial step.
The [doubling test on propagation](../propagation/twice_the_track.md) by itself
makes no claim about where the probe must be placed. We could still let that
Rule carry the signal and investigate how a material body responds.

## A different attempt

Give up exact doubling of the step between every pair of distances. Keep a
rationally prepared arrangement. Try to keep the direction right, including the
order of the pull on two neighboring probes. The
[first finite approximation](finite_pull.md) failed the latter test.

Measure lengths on the original ruler. Look at the two neighboring whole radii
$a,b$ bracketing $r$. Below one use the reciprocals of successive whole numbers
in increasing order. This choice treats a ratio and its reciprocal alike. It
permits distances as small as we like.

At either end the potential per unit strength, its slope, and the rate of change
of the slope are rational numbers. Require the new formula to agree with $1/r$
in **all three**. They govern the potential, the pull, and the relative
acceleration of nearby probes. Between the ends use the lowest degree ratio of
polynomials in $x=r^2$ that will do this, measuring degree after clearing the
reciprocal-radius comparison as
[explained here](rational_profile.md#what-fixes-the-formula).

Put $A=x+ab$ and $B=a+b$. The result is

$$
\boxed{Y(x)=\frac{B(3A^2+B^2 x)}{A(A^2+3B^2x)}.}
$$

At release use a fraction $-2M Y'(x)$ of the line to the source. As at the start
of this note $M$ denotes the strength in the acceleration per tick, using
original ruler units. If the source length in those units is $m$ and the signal
travels $u$ units per tick, $M=mu^2$. The derivative here is a **formula on the
coefficients**. For rational $x,M$ the fraction is rational. We can
[recover $x$](../../axioms/rational_questions.md#what-if-the-observer-made-the-whole-arrangement)
and [make the move](../../rules/equal_shares.md#what-the-observer-decides) when
the destination is clear. For several weak stationary sources add the vectors.

On the unit diagonal $x=2$, the fraction is $99M/280$. This is about 51 parts
per million above $M/(2\sqrt2)$. The fraction at twice that distance is closer
to the inverse-square answer. This is exactly where we broke the first
requirement.

![The fractional change of pull vanishes at the ends of each interval. It can be either positive or negative in between.](../../figures/smooth_rational.svg)

## Does this answer work?

It solves a limited construction problem. It gives an inward step that gets
strictly smaller with distance, even within each interval. It is within **300
parts per million** of the inverse square everywhere. The
[five silicon gaps](rational_profile.md#could-the-turning-wheel-tell) cannot
resolve that correction at their quoted precision.

But if we use it as the potential itself, the
[three small squares](../field/small_squares.md) fail to cancel exactly in empty
space. At the unit diagonal the spatial Laplacian per unit strength is
$-9/9800$. Over a complete shell the error cancels. In a smaller region it
needn't. And we chose the original ruler as the scale for interpolation. The
axioms don't require that choice.

So this is a finite approximation with a known defect. A theory that keeps the
exact empty-space Rule could still distinguish the field from the way a finite
measuring device responds. It would have to explain that response independently.

[Derivation and test](rational_profile.md) ·
[Reproduce the calculation](../checks/stretch.md)
