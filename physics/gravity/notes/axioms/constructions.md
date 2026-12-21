# What can we construct from the present?

> **[Axiomatic derivations](README.md)** · Midpoint decisions let us compare
> lengths and force certain placements. A separate argument limits what a finite
> sequence of Changes can force.

The [space paper](../../../../space/space_from_reason_alone.md#7-collection)
lets us group participants. We use its midpoint theorem in a drawing to prove
what the answers enforce. The
[time paper](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
describes the Change of an individual. In the constructions below every
instruction has to finish after finitely many decisions.

## Can we ask every spatial question from the new present?

Yes, in this setup. Let $T$ be the newest mark, $P$ its predecessor and $A,B$
the two bodies. Use one temporary Entity $W$. Place it so that **$T$ is the
midpoint of $B$ and $W$**. Now consider $(A,W)$.

$$
\frac{A+W}{2}=T+\frac{A-B}{2}.
$$

The distance from $T$ to this Collection is half the distance between the
bodies. The direction is the one from $B$ to $A$.

![The newest mark T is the midpoint of B and W. The line between T and the midpoint of A and W is parallel to AB and half as long.](../figures/measuring_from_the_present.svg)

_Figure 1._ Here the two bodies are eight gaps apart. The upper blue line
measures four gaps. The open circle is a Collection.

Now ask one question.

> Is $T$ more similar to $(A,W)$ or to $P$?

If it favors $(A,W)$, the bodies are less than two ruler gaps apart. A tie means
exactly two. We can use $T,A,P$ as the representatives. For the diagonal of a
square with side $PT$, we know $PT<AB<2PT$.

For any integer $m\ge2$, choose a power of two $K\ge m$. Pair down two lists of
length $K$ as in
[§9.2 of the gravity paper](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps).
Use $A,W$ and $K-2$ copies of $T$ in the first list. Use $m$ copies of $P$ and
$K-m$ copies of $T$ in the second. Their distances from $T$ are $AB/K$ and
$m\,PT/K$. The question at $T$ therefore compares $AB$ with $m\,PT$. The same
representatives still work.

**How do we put $W$ there in the first place?** We need to force $W+B=2T$. Pad
both sides equally as above, including three common reference labels, to obtain
two Collections $L$ and $Q$ representing the two means. Make two decisions from
$T$.

1. Let $T$ tie $L$ and $Q$.
2. Let $T$ tie $L$ and $(L,Q)$.

If $L$ and $Q$ had distinct marks equally far from $T$, their midpoint would be
closer to $T$. Both ties hold exactly when $L$ and $Q$ have the same mark. The
padding supplies distinct representatives for the alternatives, with $T$ as
subject. If two lists already describe the same participant, their equality
needs no question. The same procedure works for recording a position, comparing
destinations and making each temporary or final move.

**Where can $W$ wait?** In the
[drawing of §9.1](../../../gravity_from_similarity.md#91-how-to-keep-a-position),
the bodies are at height zero. The fixed references $D,E$ are at $-1,1$. The
first two clock anchors are at $2,3$. Keep $W$ at height $1/4$ on the clock line
between uses. It can be put there by the equation $8W=3D+5E$. When the newest
mark has height $t\ge4$, the reflection of any body through it has height $2t$.
All clock marks are at or below $t$, the records have negative heights, and the
hand is between the initial anchors. This leaves the reflection free. Reuse $W$
for each successive $B$ and return it before extending the ruler again. If the
setup also uses a temporary level for moving bodies, height $1/2$ is distinct
too.

For $b$ bodies the hand in
[§9.3](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
can visit $4b+1$ stops between returns home. Use $b$ to make the records, $b$ to
visit the reflections, one to return $W$, and $2b$ to move the bodies in two
passes. All comparisons for a given $B$ are finite and can be done during its
visit. If $S$ is the Collection for a hand stop, entry into the tie at $T$
between the hand and $S$ identifies that stop. All stops lie on the same side of
$T$ on the clock line. The hand and the temporary Entity have separate jobs.
Whether either acts as a material source is a separate physical question.

## One hand can do it

We can encode any finite sequence of two choices in the position of a hand. Use
an existing hand $H$ between two fixed points $L,R$. At setup put it halfway
between them. At each new mark read the switch by a Similarity question, for
instance which of two stops its moving part favors. Do the following.

- Off. Put $H$ halfway from its present place to $L$.
- On. Put $H$ halfway from its present place to $R$.

In a drawing with $L=0$ and $R=1$ this gives $h'=(h+b)/2$, where $b$ is zero or
one. One on and five off settings in order put the hand at $3/128$.

Here is how to read it. Ask $H$ which endpoint it favors. If it favors the left,
the latest setting was off. Take the left endpoint and the Collection of the two
endpoints as the new pair. If it favors the right, the latest setting was on.
Take the right half instead. A tie means we have reached the start.

![Successive questions using the same hand read off, off, off, off, off, on, then a tie.](../figures/read_one_hand.svg)

We never move the hand to read it. When we make the interval twice as large in
the drawing, the hand is in exactly the relative position it had before the most
recent move. Every endpoint we need is an existing point or a finite Collection
of $L,R$. Even if both endpoints are Collections, $L,R,H$ provide three
different representatives with the appropriate assignments.

This also settles a difficulty in **writing** a new setting. A Change can't use
$H$ in its old place as one of the points fixing its new place. At the final tie
in the search, the Collection of the two remaining endpoints acts exactly where
the hand is. That Collection uses only $L,R$. Form its midpoint with the chosen
stop. Require $H$ to be there using the
[two midpoint decisions](../../../../time/relational_foundations_of_observable_time.md#21-a-straight-line-from-two-decisions).
Reserve the open segment for the hand. It never reaches a stop or stays where it
was.

At each new mark count the marks after setup. If the count exceeds the number of
settings by one, write the new setting. If the numbers agree, the writing has
already been done. The count bounds the search even if we include a check for a
malformed arrangement. Nothing from the calculation has to survive until the
next present.

[Check the decoding of every sequence through length twelve](checks/current.md#switch-settings).
A
[choice of which setting to use](../rules/what_exists_now.md#which-setting-matters-here)
needs another instruction.

## A limit on forced positions

Start with finitely many Entities at rational squared distances in a retained
unit. In this next argument allow further perpendicular directions.

**Claim.** From such a start, any finite procedure using the following
operations has at least one allowed outcome in which all squared distances are
still rational in the original units.

- Ask a permissible Similarity question.
- Create or Change **one** Entity at a time. Specify its new relationships by
  finitely many answers, keeping all the relationships among the remaining
  Entities fixed. There is no upper bound on dimension.
- Make further choices based on answers. The procedure has to work for every
  allowed answer history, including the ones left open by earlier decisions.

## Why one Change always has a rational option

Use the
[finite record test in §29](../../../../space/formalized.md#29-proof-of-the-finite-record-test-t3)
and the
[description of a Change](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
Choose an unchanged point as origin. Take a basis of differences to unchanged
points with Gram matrix $H$. Its entries are rational by the distance identity
$2x\cdot y=|x|^2+|y|^2-|x-y|^2$. Solving linear equations shows that all
unchanged points have rational coefficients in this basis. The basis need not be
orthonormal.

Let $a$ be the coordinates of the projection of the new position on this span
and $s$ its total squared distance to the origin. Its dot products with old
vectors are linear in $a$. Each question therefore gives a rational affine
equality or a strict inequality in $(a,s)$. Requiring the new individual to miss
every old one gives further strict inequalities. The only other condition is

$$
Q(a,s)=s-a^{\mathsf T}Ha\ \geq\ 0.
$$

The excess is the squared length in an extra perpendicular direction. Every
feasible choice gives a drawing preserving all old answers.

The equalities cut out a rational affine space. If some feasible point has
$Q>0$, choose a sufficiently close rational point in that space. The strict
inequalities stay true. Otherwise take a feasible point with $Q=0$. The strict
inequalities hold throughout a neighborhood in the affine space. Therefore $Q$
has a local maximum there, since there is no feasible point with $Q>0$. Its
directional derivatives along the affine space all vanish.

These stationary equations are **linear with rational coefficients**. Their
solutions in the affine space form another rational affine space. The quadratic
is constant there, since its derivative vanishes along every segment in that
space. Its value is zero. Again choose a nearby rational point there, keeping
the strict answers. This proves the claim for one operation, including a
tangency. With zero unchanged points there are no new pair distances to handle.

Repeat the argument at each operation. A query about already chosen points just
reads the answer from the current drawing. At every creation or Change we can
keep rational squared distances. The construction must finish on this history
too. Comparing with an unchanged ruler fixes the unit throughout.

This restriction concerns a sequential construction. A simultaneous finite
record can impose relationships on several undetermined points at once. The
[four ties that force the golden ratio](../../../../math/golden_ratio.md#2-how-many-questions-was-that)
illustrate the difference. An extra dimension bound, a jointly selected
configuration, an irrational reference already present, or a stronger primitive
would require a separate analysis.

## What this rules out

If $x$ and $y$ are displacements from the same retained point, then

$$
2x\cdot y=|x|^2+|y|^2-|x-y|^2.
$$

On the rational history the right side stays rational. A prescription that
requires an irrational dot product on **every** history cannot be forced in this
setup. This is the part of the
[orbit example](../traditional/checks/reaction.md#one-turn-that-cannot-be-written)
that uses the space construction. The prescribed orbit has its own physical
assumptions.

[Recovering a position](finding_the_body.md) ·
[A whole interval of inputs](finite_decisions.md) ·
[Rational comparisons](rational_questions.md)
