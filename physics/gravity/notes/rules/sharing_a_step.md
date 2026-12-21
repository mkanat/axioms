# What if two Entities would land together?

> **[Proposed Rules](README.md)** · Resolving coincident destinations requires a
> choice about how the bodies share a step.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Put two Entities at $0$ and $2$. Give the first a step of $2$ to the right and
leave the second at rest. Both would land at $2$. The Observer can see this in
the records before making either move.

Try a Rule.

> When several Entities would land together, give them a common step. Keep the
> motion of the group unchanged.

The [pair Rule](inertia.md) gives us the value of that step. The total is $2$.
Both have to take $1$. They land at $1$ and $3$, still two units apart.

This makes a physical choice. We could also exchange their steps. That would put
them at $0$ and $4$, with exactly the same midpoint. The requirement that
individuals remain distinct allows both outcomes.

## Three Entities

Add a third Entity at rest at $3$. Look what happens when the first two share.

| Proposed destinations | First | Second |  Third |
| --------------------- | ----: | -----: | -----: |
| Before sharing        |   $2$ |    $2$ |    $3$ |
| First two share       |   $1$ |    $3$ |    $3$ |
| All three share       | $2/3$ |  $8/3$ | $11/3$ |

The first two have already agreed to move together for this tick. Now the second
and third would meet. Keep the earlier agreement and join all three. The two
steps of $1$ and one of $0$ give each member $2/3$.

## Will this always finish?

Start each tick with every individual in a group of its own.

1. For each group compute the common step from the original proposals of **all
   its members**. Add that step to each member's present position.
2. Join all groups whose destinations overlap, including every chain of such
   overlaps. Do this for all overlaps in the same round.
3. If any groups joined, repeat. Otherwise take the steps and forget the groups.

Two members of one group start in different places and take identical steps.
They cannot land together. So any conflict reduces the number of groups. With
$N$ Entities there can be at most $N-1$ rounds of joining.

We can need every round. Give the first Entity a step of one and leave the
others at rest. Put the second one unit ahead, the third another half ahead, the
fourth another third ahead, and continue. When the first $k$ share, each gets
$1/k$. The last of those $k$ reaches the next waiting Entity. Exactly one joins
each time.

Only the final destinations are occupied. For the
[Rule using ruler gaps](counting_gaps.md) each proposed position is a rational
combination of recorded positions. Sharing keeps that property.
[Comparing the sums](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
detects an overlap. Then the Observer can use
[temporary positions](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
to move each individual separately. Two Entities exchanging places have distinct
destinations and need no sharing.

## Eight corners

Place eight Entities at the corners of a cube and release them from rest. Use an
edge of $9/8$ ruler gaps, for example. Even the longest diagonal has squared
length $243/64<4$ in these units. **Every pair takes two gaps to span.**

Each corner would move an eighth of the way toward each of the other seven,
adding all seven contributions. Add the present position to those steps. We get
one eighth of the sum of all eight positions, the very same destination for
everyone.

The proposed steps add to zero. Sharing gives each Entity zero. The next tick
poses exactly the same problem. **The cube stays still.**

Remove one corner and start again. Each remaining Entity has six companions.
Writing $S$ for the sum of the seven positions, a corner at $x$ goes to

$$
x+\frac{S-7x}{8}=\frac{S+x}{8}.
$$

The difference between any two destinations is an eighth of their original
difference. All seven move and no two meet. The result works for any arrangement
with these gap counts. A perfect cube is unnecessary.

Sharing erases relative motion. For proposed steps $v_i$ and their common
replacement $d$, the drop in the sum of squared step lengths is
$\sum_i\lVert v_i-d\rVert^2$. The stationary cube is one consequence we would
have to accept or find reason to reject.

[SharedSteps.lean](../checks/SharedSteps.lean) checks termination, preservation
of the total, the loss in squared lengths and the absence of any correction when
the destinations are already distinct.
[CountingGaps.lean](../checks/CountingGaps.lean) checks the general release
calculation and the repeated motion.
