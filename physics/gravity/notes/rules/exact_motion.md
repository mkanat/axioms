# Exact motion on the original ruler

> **[Proposed Rules](README.md)** · Exact placement is tested for a chosen
> response at one gap and a particular rule for counting gaps.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Use the [first ruler](original_ruler.md) to give the clock its gap. Write that
gap as one. Try the proposed Rule with $F(1)=1$.

> Repeat the last step. For every material companion $r$ units away add a step
> of $1/r^2$ units toward it.

Can the Observer carry that out with finite Similarity decisions? We can prove
it for some arrangements for every finite number of ticks.

## One unit apart

Release two material Entities $A,B$ from rest one unit apart. Each takes a whole
step toward the other. **They exchange places.** At the next tick the pull has
reversed direction. It exactly cancels the step each would have repeated.

| Ticks since release | Position of $A$ | Position of $B$ |
| ------------------: | --------------: | --------------: |
|                   0 |               0 |               1 |
|                   1 |               1 |               0 |
|                   2 |               1 |               0 |
|                   3 |               0 |               1 |
|                   4 |               0 |               1 |

After four ticks both are back where they started, at rest. The cycle repeats.
An Observer who only compares the distance between the two sees **one unit at
every reading**. We need the records of the individual Entities to see the
motion. The
[temporary positions](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
let the Observer exchange them without ever putting both in the same place.

With the [share](gravity_and_the_present.md#what-if-the-rectangle-is-a-square)
each would take half a step. Both would arrive at the midpoint.

The ratio also has a collision problem. At separation $r$ the two steps from
rest add up to $2/r^2$. They meet precisely when $r^3=2$. More generally, a
multiplier $c>0$ puts that first collision at $r^3=2c$. Changing the strength
can move this problem to another separation. If every positive real separation
is allowed, we need a Rule for what happens there. One proposal is to
[share the step](sharing_a_step.md) whenever the destinations coincide.

## Two and a half units apart

Release the pair from rest again. Each takes a step of $(2/5)^2=4/25$ of a unit.
The remaining distance is

$$
\frac52-\frac8{25}=\frac{109}{50}.
$$

How does the Observer put a step of that length on the right line? The step is
$8/125$ of the separation already there. Retain the old positions. The
[integer sum construction](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
can put $A$ at $A'$ by requiring

$$
125 A'=117 A+8B.
$$

Exchange the letters for the other body. Both use the positions at the start of
the tick. At the next reading the added step is $(50/109)^2$ units. Keep the
previous motion too.

Start closer together, say half a unit apart, and the Rule gives each body
**four units** of extra motion. They exchange order on the first step. The
original ruler sets no lower limit on separations. The large response at close
approach is a consequence of extrapolating this proposal.

## When does the construction keep working?

Start any finite number of material Entities at rest on the same line, at
rational positions in original units. Use the unchanged clock anchors as the
unit reference, clear of the line of motion as in
[§9.1 of the paper](../../../gravity_from_similarity.md#91-how-to-keep-a-position).
As long as the bodies are distinct, the Observer can find the exact rational
separation $r=a/b$ by trying positive integer pairs in order of increasing sum.
The [comparison at the present](../axioms/squaring.md#the-general-question) ties
at $q=a^2$ clock entries and $p=b^2$ body entries.

The inward step is $b^2/a^2$ units, or **$b^3/a^3$ of the present line**. Every
coefficient of every destination is rational, so the Observer can clear
denominators and use the same integer sums as before. The positions remain
rational. The numbers can get very large. We claim finite work at each mark,
with no uniform bound.

We still need to know whether the proposed positions coincide.

### A family that never coincides at a reading

Write the initial positions with a common positive denominator $m$. Suppose a
prime $p$ divides $m$ and the numerators all have different remainders on
division by $p$. For example, use $0/3,4/3,11/3$ with remainders $0,1,2$. The
prime is only a way of checking the starting arrangement. It never enters the
Rule.

**Claim.** These bodies occupy distinct positions at every reading.

Consider all fractions whose reduced denominators are free of $p$. This includes
zero. We can add, subtract and multiply such fractions without introducing $p$
into the denominator.

Suppose each body has moved from its starting position by such a fraction. This
holds at the two starting readings. A signed gap between any two bodies now has
the form

$$
\frac{a}{m}+\frac{b}{d}=\frac{ad+bm}{md}
$$

with $p$ dividing $m$ and dividing neither $a$ nor $d$. The numerator cannot be
divisible by $p$, since $ad$ is not and $bm$ is. In particular the gap cannot be
zero. **Taking the reciprocal moves the surviving factor of $p$ out of the
denominator.** The square of the reciprocal has a denominator free of $p$.

Consequently every contribution to the next change of step has a denominator
free of $p$. So does the previous step, by subtraction. Adding all of these to
the displacement so far preserves the hypothesis. This proves the claim by
induction. The
[temporary positions](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
let the Observer move one body at a time even if a destination was occupied at
the preceding reading.

For two bodies this includes **every positive noninteger rational starting
separation**. Put one at zero, write the other in lowest terms and choose any
prime divisor of its denominator. The claim concerns positions at readings. The
Rule specifies no continuous path between them.

## A turn off the line

We can also realize a circular orbit. Put two bodies opposite each other at
distance one from their common midpoint $O$. Require each body to move exactly
half a unit between the first two readings, with the two bodies still opposite
at radius one. The half unit is a straight chord.

As in the
[first orbit construction](../../../gravity_from_similarity.md#8-can-two-bodies-keep-falling-without-getting-closer),
we choose the first two positions. Call the first body's positions $X,Y$. Form
$K=(X,(O,X))$. Require $OY=OX$ and $YK=YX$. The second tie puts the projection
of $Y$ onto $OX$ at $7/8$ of the radius because $K$ is at $3/4$. One drawing has
$X=(1,0)$ and $Y=(7/8,\sqrt{15}/8)$ with $O$ at zero. The chord has length
$1/2$.

At separation two the Rule adds a quarter of a unit toward the other body. Write
$x,y$ for the first two positions relative to $O$. The next one is

$$
z=y+(y-x)-\frac14 y=\frac74 y-x.
$$

Since $x,y$ have length one and $x\cdot y=7/8$, we get $y\cdot z=7/8$ and
$|z|^2=1$. The second body moves to $-z$. The same conditions hold again, and
the pair keeps turning through every finite number of readings.

## Limits and checks

On the line the exact separation in ruler units is rational. In the orbit it
stays exactly two. A unit square already has an irrational diagonal. Merely
retaining the original ruler cannot tell the Observer how to turn a prescribed
length onto every such line. The
[square example](equal_shares.md#what-can-go-wrong-with-a-square) and the
[finite-decision result](../axioms/finite_decisions.md) still apply.

[ReadingIntervals.lean](../checks/ReadingIntervals.lean) verifies the first
collision condition. [RulerLine.lean](../checks/RulerLine.lean) verifies the
four-tick cycle, the recurrence and absence of coincident positions for the
stated family. [RulerOrbit.lean](../checks/RulerOrbit.lean) verifies the orbit
recurrence and its preservation of the radius and chord. The translations into
finite decisions are given in prose. From the repository root, run

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/RulerLine.lean
lake env lean ../../../physics/gravity/notes/checks/RulerOrbit.lean
```
