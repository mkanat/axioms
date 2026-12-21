# How many different fractions can a finite Rule give?

> **[Axiomatic derivations](README.md)** · A limit on exact constructions for a
> specified family of drawings. The interval of inputs and the radial outcome
> are conditions of the problem.

[Gravity](../../README.md) ·
[The present and finite Changes](../topics/present.md)

_Research notes, December 20, 2026_

Take two material Entities at rest, and let the only measuring apparatus be the
perpendicular clock and records of
[Gravity from Similarity, §9](../../../gravity_from_similarity.md#9-how-the-observer-can-carry-out-a-tick).
At the next present, suppose the first Entity moves some fraction of the way
toward the second. Could that fraction vary smoothly with their separation?

**Under the finite construction requirements below, it has to stay constant if
it is continuous.** Even allowing a different number of questions at every
separation, a single tick can give at most countably many different fractions. A
nonconstant response can change from one fraction to another as the Observer
gets a different answer.

## The assumptions

1. The Rule is to work throughout an interval of positive separations measured
   in ruler gaps. It suffices to consider $A$ at the spatial origin, $B$ on one
   spatial axis and the clock on another. All other initial positions are fixed
   affine combinations of these and the clock marks, as for the records of a
   pair at rest. We can omit unnecessary references.
2. A tick uses finitely many actual questions, decisions, creations and Changes.
   The number may depend on the answers. Use finite descriptions of participants
   and ordinary label indices. Every permitted history left open by those
   decisions must give the requested step.
3. The step must be exactly along the pair's line. No extra rule selects a
   preferred drawing, limits its dimension, or reads an arbitrary real number in
   one operation.

These are the conditions of a particular **construction task**. They use the
[space paper's rules for finite reasoning](../../../../space/formalized.md#6-finite-reasoning-in-a-construction-paper-72-and-3639)
and the
[time paper's one-Entity Changes](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
The premise that a physical Rule has to cover a whole interval of starting
separations is extra. One universe might realize only some separations.

## Put two drawings together

Suppose two runs took exactly the same path. Write down the operations, the
participants in each actual question, the answers, and any triggers tested.
Earlier answers that no operation consults need only be preserved within their
own histories.

Fix the ruler gap at one in each drawing. At every stage put each label at the
combined position

$$
p=\frac{1}{\sqrt{2}}\,(p_1,p_2).
$$

The two entries use perpendicular sets of coordinates. This is a proof about
possible drawings. The Observer never has to construct the combined position or
the square root.

- Midpoints combine in the same way, so the formula holds down to the last
  branch of every nested Collection.
- Every squared distance is the arithmetic mean of the two original squared
  distances. Two strict preferences in the same direction remain strict, and two
  ties give a tie. Non-Coincidence is preserved.
- At a Change we can align the drawings before and after on their fixed points.
  The unchanged ruler fixes the scale, and
  [T3b](../../../../space/formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3)
  gives rigidity. At a creation align on all earlier points. Extra perpendicular
  directions are available when needed. Thus every unasked answer among the
  fixed points is also preserved across the operation.
- The new starting arrangement still has a unit ruler and the bodies at rest on
  a perpendicular line. Its squared separation is the mean of the two starting
  squared separations. Its records are the required affine combinations. All
  decisions on the path still work.

Now let $x_1,x_2$ be the two original nonzero separation vectors, and let $a,b$
be the fractions used by the first Entity in the two drawings. The combined
separation and the combined step are

$$
x=\frac{(x_1,x_2)}{\sqrt 2},\qquad
v=\frac{(a x_1,b x_2)}{\sqrt 2}.
$$

For the combined step to equal $c x$, we need both $a=c$ and $b=c$. **One path
can give only one fraction.** This argument also works for the change of the
relative vector when the two Entities move together.

There are only countably many finite paths. A continuous function that takes two
different values on an interval takes every intermediate value, an uncountable
set. This proves the result.

In fact, using $\sqrt{\lambda}$ and $\sqrt{1-\lambda}$ instead of the two equal
weights gives every intermediate squared separation on the same path. If the
outcome is uniquely prescribed, each path covers an interval, possibly a single
point. Away from the countably many endpoints, the fraction is locally constant.

## Application to the projections

For example, suppose we request the following fraction of the line for
$r=AB/PT$.

$$
c(r^2)=\frac{1}{r(1+r^2)}.
$$

At separations two and three it gives $1/10$ and $1/30$. It is continuous and
strictly decreasing on every positive interval. No finite construction of the
stated kind can give that exact output over such an interval. The same argument
applies to a requested fraction $1/r^3$.

[Why we requested those particular outputs](../rules/ratio_or_share.md#how-does-that-make-something-fall)
is a separate physical question.

The conclusion is about a universal single-tick instruction. It leaves room for
the [equal-share Rule](../rules/equal_shares.md), for observations at finite
accuracy, and for a smooth law as a limit of many events. A different primitive
that rotates lengths exactly, or a prescribed scaffold that excludes the
combined initial states, would change the assumptions. The
[square calculation](../rules/equal_shares.md#what-can-go-wrong-with-a-square)
gives an independent obstruction on one rational initial arrangement.

## What Lean checks

Write $s=x\cdot x$, $z=x\cdot v$, $w=v\cdot v$. A radial step has $sw=z^2$. If
two radial steps use fractions $a,b$ at squared separations $s,t$, their
combined triple has determinant

$$
\frac{s+t}{2}\frac{sa^2+tb^2}{2}
-\left(\frac{sa+tb}{2}\right)^2=\frac{st}{4}(a-b)^2.
$$

[FinitePull.lean](../checks/FinitePull.lean) verifies closure under averaging
for positive semidefinite Gram matrices satisfying linear ties and strict
inequalities. It allows a different finite matrix size and tests for each path.
It verifies the one-fraction argument, countability, the continuous case and the
contradiction for the projection formula. It assumes the encoded paths cover the
chosen interval of positive inputs and have radial outcomes. Two arguments
remain in prose. We explain how to encode the paper's histories as paths and why
the inputs following any one path form an interval.

From the repository root, run

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/FinitePull.lean
```

The final theorem uses only Lean's standard axioms of propositional
extensionality, classical choice and quotient soundness.
