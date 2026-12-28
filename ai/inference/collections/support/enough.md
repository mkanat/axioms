# How many Entities are enough for the first k decisions?

Let $F(k)$ count the largest number of individual Similarity answers forced by
$k$ simple Collection decisions, starting with no other facts. Each participant
can be an individual or a pair of individuals.

**Exactly $k+2$ Entities suffice to attain $F(k)$, for every $k\ge 1$.** Fewer
Entities cannot attain it. Extra Entities cannot increase it.

For example, three decisions on five Entities can settle at least 25 of the 30
individual questions. Four Entities have only 12 questions. If we use six or
more Entities in the three decisions, after canceling common contributions, we
can settle at most 24.

Equivalently, if we have $n$ Entities and a budget of at most $k$ decisions, the
exact dependence on $n$ is

$$
F(k,n)=\min\left\{3\binom n3,F(k)\right\}.
$$

Indeed when $3\le n\le k+1$, the
[straight-line construction](../../notes/collections.md#one-extra-answer-always-suffices)
settles every question with $n-1$ decisions.
[Three decisions](three_decisions.md) give exactly 25,
[four decisions](four_decisions.md) give 53 and
[five through eight](more_decisions.md) give 97, 160, 243 and 351. For larger
values there are [general bounds](simple_growth.md) and a
[finite formula with a dimension shortcut](finite_formula.md).

## Why fewer cannot suffice

Write $T(k)=3\binom{k+2}{3}$. The [construction](simple_growth.md) on $k+2$
Entities settles at least $T(k)-(2k-1)$ questions. Even settling every question
among $k+1$ Entities would give only $T(k-1)$, since

$$
T(k)-T(k-1)=3\binom{k+1}{2}>2k-1.
$$

## Why more cannot help

Use the [row space for the first decisions](first.md#building-the-row-space). It
has dimension $d\le k$. Every triple with even one forced answer is the exact
support of a row. As in the
[equality argument](first.md#when-is-the-maximum-reached), choose the generic
rows to keep every label occurring in either factor of any test.

If $d<k$, the bound $3\binom{d+2}{3}$ already gives at most $T(k-1)$. Suppose
$d=k$. Take a basis with an identity matrix in $k$ pivot columns, and call the
remaining part of each basis row its tail.

In the count of triple supports, a pair of pivots can contribute at most two
triples using exactly those two pivots. **To contribute both, their tails must
have the same two-element support.** Indeed two combinations using both rows
must give two different coordinate axes on the tail. Thus the tails span that
coordinate plane. Neither tail can itself be an axis, since that axis would then
require only one pivot.

Group the pivots according to the two-element support of their tails. Give each
pivot whose tail has any other size its own separate group. If more than $k+2$
labels occur and $k\ge2$, there must be at least two groups. A group of size $s$
has $s(k-s)\ge k-1$ pairs across its boundary. Each such pair loses at least one
triple from the original count. Consequently the number of forced answers is at
most

$$
T(k)-3(k-1)<T(k)-(2k-1)\qquad(k\ge3).
$$

For $k=2$ the
[two-decision argument](first_two.md#why-four-labels-suffice-for-the-upper-bounds)
gives at most six answers on more than four effective labels, below nine. For
$k=1$ a single row using more than three labels has no triple support.

Finally, a label canceling from both factors contributes equally to all three
participants. For a nontrivial simple test this can only mean three pairs with a
common member. Canceling it gives an ordinary comparison of the remaining three
individuals. That comparison can itself be asked using three pairs on those same
three labels, by taking the pair opposite each individual in the triple. All
distances are then halved.

Thus we can ask the effective questions on $k+2$ labels. Any alternative drawing
on those labels extends to a larger universe by placing the unused individuals
at arbitrary distinct new positions. It follows that deleting the extra labels
preserves the inferences.
