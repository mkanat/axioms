# Can the Observer carry a change without drawing a sphere?

[Gravity](../../README.md) · [Which Change reaches us?](README.md)

[Three marks](three_marks.md) ·
[Mathematical argument](how_the_change_spreads.md) ·
[Exact calculations](../checks/three_marks.md)

What does it mean to say that a Change reaches another body? Try
[one switch and two receivers](../present/what_exists_now.md). Any record we use
has to be readable from what exists at the time of the question.

Suppose that in order to change one hand we had to ask another hand at every
point on a sphere what it said. That would be a serious problem. The
[space paper](../../../../space/space_from_reason_alone.md#8-reasoning-may-only-use-points-that-exist)
lets us use only points that exist. A
[Change](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
has to be made with finitely many decisions.

Can a few directions do the work?

## One reason six neighbors won't do

Try equally weighted copies at the two ends of each of three perpendicular
rulers. Enlarge this pattern by factors of two and three on the next two marks.
Look four units east. The only way to get there in two applications of the
pattern is to go east both times.

| Procedure                          | Amount arriving four units east |
| ---------------------------------- | ------------------------------: |
| Two ticks, start again, two ticks  |                          $4/36$ |
| Three ticks, start again, one tick |                          $3/36$ |
| One tick, start again, one tick    |                             $0$ |

The [three-mark identity](how_the_change_spreads.md#the-three-mark-test)
requires the first row to be the sum of the other two.

Take **any finite list** of displacements. Combine duplicates and omit zero
weights. Choose a farthest nonzero displacement $x$ and look along its
direction. No other displacement projects as far. At $4x$ the calculation now
gives $4w^2$ against $3w^2$, where $w$ is the weight at $x$. Even negative
weights can't save this proposal. The [Lean proof](../checks/ThreeMarks.lean)
checks this argument after projection.

This rules out using the same enlarged finite pattern on **arbitrary** records.
It leaves two useful ways to proceed.

### Could the midpoint simply average the present hands?

Even an unlimited list with positive weights would have a problem. In the units
above, the
[derived midpoint operation](how_the_change_spreads.md#what-acts-on-the-present-reading)
on a sinusoid is $\cos q$. Along any ruler this is the result of placing half
the weight one unit ahead and half one unit behind.

That prescription would have to hold for the projection of a single spatial
distribution along **every** ruler. The first and second coordinates would both
have to be $\pm1$. The projection on their diagonal would then be $0$ or
$\pm\sqrt2$, never $\pm1$. This is impossible in two or more directions.

The midpoint between the old and new readings is still an ordinary Collection.
To supply its location we need signed differences of the present records, even
though the response to a single kick is positive.

## A finite list of readings that describes the whole pattern

Suppose a prepared set of hands records a polynomial in three ruler coordinates
of known finite degree. This is a restriction on the preparation. A finite
sample alone cannot tell us it is true.

For example, let the reading be the square of the first coordinate, $x^2$. After
one free change of step with that pattern, what has reached the origin three
ticks later? The mean of $x^2$ on the sphere of radius three is three, since the
three mean squares are equal and sum to nine. Multiply by three for the repeated
steps. The answer is **nine**. No point on that sphere had to be consulted.

To do this at any chosen place, measure distance in units of the distance
traveled in one tick. For a polynomial $f$ let $L$ mean the sum of the second
derivatives in its three variables. Compute it on the coefficient list,
replacing a power $x^m$ by $m(m-1)x^{m-2}$ when $m\ge2$ and by zero otherwise.
The free response, half the midpoint operator $A$ at one tick, and the held
response are given by

$$
\begin{aligned}
K_n f &= \sum_{j\ge0} \frac{n^{2j+1}}{(2j+1)!}L^j f,\\
C_n f &= \sum_{j\ge0} \frac{n^{2j}}{(2j)!}L^j f,\qquad A=2C_1,\\
H_n f &= \sum_{j\ge0} \frac{n^{2j+2}}{(2j+2)!}L^j f .
\end{aligned}
$$

Each application of $L$ removes two degrees. **All three sums stop.** For a
justification expand the polynomial in a displacement along the direction of a
unit vector. The odd moments of its projection vanish and the $2j$-th moment is
$1/(2j+1)$ by the uniform projection result. Expanding in arbitrary directions
fixes all the mixed terms as well. This gives $K_n$. The cosine and held series
follow from the same power series identities in the
[derivation](how_the_change_spreads.md#what-acts-on-the-present-reading).

The Observer can retain rational coefficients or recover them from a finite
table. For degree at most $m$ in each variable use $m+1$ distinct rational
positions in each direction. Interpolate on one ruler at a time. The
interpolation weights at rational positions are rational, being products of
ratios of differences. This gives an update on a finite set of records without
an infinite environment.

### What does a hand record?

Keep two fixed references one unit apart. For each entry keep a separate base at
a different height off the material level. Put a hand on the line through its
base parallel to the original unit, using the hand's signed displacement for the
entry. To avoid occupying the base mark when the entry is zero, use the midpoint
of two fixed labels at opposite offsets in an independent direction for the
base. Choose distinct spare levels away from the clock and its records. The
levels, the perpendicular reference and the indexing of entries are part of the
preparation.

If a rational number $p/q$ is given by counts, require $q$ times the hand's
displacement to equal $p$ copies of the reference displacement. More generally
any required rational linear combination of such entries gives an equality of
integer sums of **differences** after clearing denominators. Use the
[two ties at the newest mark](../early_rules/equal_shares.md#can-we-ask-every-spatial-question-from-the-new-present)
to force each equality. Padding supplies distinct representatives. Keep old and
new tables on separate levels. Change one hand at a time and only then exchange
the roles of the tables. Equal entries on different levels never require
coincident Entities.

The recurrence is linear with fixed rational coefficients for a given table. One
can compile it into these ties. We do not require a primitive operation that
reads an arbitrary real number from a position.

## A finite history of stationary sources

There is another case that needs no polynomial table. Give a source a known
strength $B$ as measured in the
[exterior response](how_the_change_spreads.md#the-amount-per-unit-volume). Put
the receiver a distance $r>0$ from it. Take the front to include its boundary.
That convention is extra. Ask from the newest mark how many whole steps of the
disturbance are needed to reach the receiver.

$$
m=\min\{k\ge1:r\le ku\}.
$$

Here $u$ is the distance traveled per mark. It need not be the original ruler or
a minimum distance. For the finite test use a known rational ratio of $u$ to the
time-ruler gap. Compare by successive doubling, then search the finite interval,
as in [counting gaps](../early_rules/counting_gaps.md).

A source turned on at mark zero gives nothing at this receiver until mark $m$,
then $B/r$. Let $B_i$ be a sequence of strengths at this one location, zero
before preparation. Treat every **difference** $B_i-B_{i-1}$ as another such
switch. Add them. At a reading $n$,

$$
\boxed{Y_n(r)=\frac{1}{r}
\sum_{i=0}^{n-m}(B_i-B_{i-1})=\frac{B_{n-m}}{r}.}
$$

An empty sum gives zero. This convention gives the two neighboring input
strengths half weight each in the driven recurrence, since each new switch
receives a half input on its first update. A different start convention could
produce a different delay.

For a known rational $r$ in ruler units and rational $B_i$ this is a finite
calculation. One can also find an unknown **promised rational** $r$ by
enumerating positive integer ratios and testing for a tie. For two stationary
points $P,Q$ whose separation and direction are known, a steady response gives
the proposed step change for the probe at $P$,

$$
\Delta^2 P=\frac{B}{r^3}(Q-P).
$$

Use the [two-radius test](three_marks.md#what-would-make-a-body-fall) to read
the slope. Midpoint and double-distance positions can be represented by
arithmetic on the records. This slope formula requires the same steady strength
at both readings after arrival. Add the vector contributions of stationary
sources before making the Change. The
[record and movement procedure](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
applies while the destinations are distinct.

We do not have an exact finite instruction of this kind for arbitrary real
separations. The [finite-decision obstruction](../present/finite_decisions.md)
would apply to a nonconstant continuous fraction on an interval with just the
specified initial apparatus. Nor can we keep using the steady slope for a moving
source. Its front, direction and strength history have to be taken into account.

## One unit per Entity

Try one definite way of fixing the size of the effect. Use the distance a
disturbance travels per tick as the length unit. Give each distinct material
Entity **one unit of input** to the steady equation, summed over space in cubic
units. Let the probe change its step by the slope with no multiplier. In these
units $u=1$ and $N$ Entities give $B=N/(4\pi)$.

Suppose the disturbance travels at the speed of light $c$ in the laboratory. For
a tick of duration $\tau$, converting the inverse square into SI gives

$$
a=\frac{K}{R^2},\qquad K=\frac{N c^3\tau}{4\pi}.
$$

Use the [gold sphere](../strength/ruler_limit.md#how-much-did-the-sphere-pull).
Its driven signal gives $K$ about $5.8\times10^{-15}$ cubic meters per second
squared. If each atom contributes even one distinct Entity, the source contains
at least $2.65\times10^{20}$ of them. For the proposed Planck tick, $K$ would be
at least **30** in the same units. Larger or varying counts above this minimum
only increase the disagreement.

So drop this normalization. Under the other assumptions the tick would have to
last at most about $10^{-59}$ seconds. Nothing here makes the spacing of the
time marks depend on the source. Also, the finite rational construction took the
exterior $B$ as input. It did not manufacture $1/(4\pi)$ as a rational number by
a sequence of ties.

[Exact checks and inputs](../checks/three_marks.md) ·
[Can we predict the absolute strength?](../strength/source_strength.md)
