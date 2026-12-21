# Eight Rules, one release

> **[Proposed Rules](README.md)** · A thought experiment distinguishes eight
> proposed instructions on one prepared arrangement.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Hold two individual Entities **one and a half ruler gaps apart**. Keep them
there for at least one tick. Release both. Watch the same one for two ticks.

That is enough to distinguish eight proposals in these notes. Three of them give
exactly the same first fall. On the next tick one gives a stronger pull, one
repeats the pull and one gives a weaker pull.

[Which experiments have actually tested these differences?](../traditional/early_rules/existing_experiments.md)

## What to watch

Call the original separation $R$ and the gap between successive time marks $h$.
We chose $R=3h/2$ because it takes two whole gaps to span that distance. Three
half gaps match it exactly.

Take the original direction toward the companion as positive. Write $a$ for the
first step. Write the second step as $a+b$. **The second pull is $b$.** Both
Entities move. Their separation after one tick is $R-2a$.

![The first three readings of one Entity. Three Rules give the same first step. At the next reading the recorded projection repeats the change, the present projection increases it and the refinement decreases it.](../figures/one_release.svg)

_Figure 1._ Follow the individual even when the pair exchange order. The lighter
part of the second step repeats the first step. The darker part is the
additional motion.

Here are all eight answers. Each row uses the specified strength in the linked
proposal. We use the original pair as the clock anchors.

| Proposed Rule                                                                                                    | First step $a/R$ | Second pull divided by first, $b/a$ |
| ---------------------------------------------------------------------------------------------------------------- | ---------------: | ----------------------------------: |
| [Screening](../../../gravity_from_similarity.md#6-the-rule-at-any-reading)                                       |            $1/4$ |                               $1/2$ |
| [Inverse square](original_ruler.md#the-proposed-rule)                                                            |           $8/27$ |                           $729/121$ |
| [Projection using the present pair](gravity_and_the_present.md#how-would-that-make-anything-fall)                |           $8/39$ |                         $2197/1205$ |
| [Projection using the recorded pair](../traditional/early_rules/recorded_positions.md#the-geometric-choice)      |           $8/39$ |                                 $1$ |
| [Refining old comparisons](refining_a_step.md#a-rule-with-a-memory)                                              |           $8/39$ |                             $23/39$ |
| [Counting gaps](counting_gaps.md)                                                                                |            $1/8$ |                               $3/4$ |
| [Equal shares](equal_shares.md#one-possible-rule-that-the-observer-can-carry-out)                                |           $1/10$ |                               $4/5$ |
| [Equal shares after repeating the motion](equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first) |           $1/10$ |                               $3/5$ |

## Why the three identical falls separate

Use ruler gaps as units. The projection at $3/2$ gives each Entity
$1/(1+(3/2)^2)=4/13$. The two are now $3/2-8/13=23/26$ apart.

- **Use their present positions.** The smaller separation gives a larger pull,
  $1/(1+(23/26)^2)=676/1205$.
- **Use their recorded positions.** The pair are still on the same line. The
  earlier separation is $3/2$. Each gets $4/13$ again.
- **Refine the earlier comparisons.** The first half-gap comparison of the
  original separation already gets it exactly. Further refinements of that
  record add nothing. The new separation and the old one both give two parts on
  the first pass, since this Rule requires at least two. The old correction
  therefore gives the same **fraction** of a shorter line. The pull falls in
  proportion to the separation, by a factor of $23/39$.

For equal shares the distinction is even simpler. The first step is $R/10$. The
remaining separation is $4R/5$. Repeating both steps would reduce it to $3R/5$.
Which line do we take a tenth of? The two answers give the last two rows.

## Two questions to identify the Rule

Suppose we are promised one of the eight. Compare $13a$ with $4h$. The first
three-way answer tells us which comparison to make next.

| First answer | Compare        | Less                | Tie           | Greater        |
| ------------ | -------------- | ------------------- | ------------- | -------------- |
| $13a<4h$     | $4b$ with $3a$ | Repeat motion first | Count gaps    | Equal shares   |
| $13a=4h$     | $b$ with $a$   | Refine              | Recorded pair | Present pair   |
| $13a>4h$     | $8a$ with $3h$ | None of these       | Screening     | Inverse square |

The $4/13$ is the prediction we just calculated. The other ties use the counting
and screening rows. No number in this test adjusts the motion.

A single Similarity answer has only three possibilities. Two answers suffice to
tell these eight apart. **The promise matters.** If the first step is an
eleventh of the separation, all eight are wrong even though the questions will
select a row. Check the predictions in the first table as well.

## Asking from the new present

We can set up the separation using the
[apparatus of §9.1](../../../gravity_from_similarity.md#91-how-to-keep-a-position).
Put $A$ halfway between the fixed references $D,E$. The clock anchor $U_0$ is
then three gaps from $A$. Place $B$ so it ties $D$ with $E$ and $A$ ties $B$
with $(A,U_0)$. This puts the pair on the material level with exactly the
required separation.

Keep [records](../../../gravity_from_similarity.md#91-how-to-keep-a-position)
$X,Y,Z$ of the watched Entity at release and the next two readings. Call the
last time mark $T$ and its predecessor $P$. Reflect $X,Y$ through $T$ to get
$W_X,W_Y$. The
[two ties at the present](../axioms/constructions.md#can-we-ask-every-spatial-question-from-the-new-present)
can place each reflection. Both places are free above the clock. They are
distinct because the first step was positive.

Form $U=(Y,W_X)$ and $V=((Z,X),W_Y)$. In a drawing,

$$
U-T=\frac{Y-X}{2},\qquad
V-T=\frac{Z-2Y+X}{4}.
$$

Thus $T$ sees $U$ at distance $a/2$, $V$ at $b/4$ and $P$ at $h$. Make two
lists, fill each to sixteen entries with $T$ and pair down. Ask $T$ which result
is more similar to it.

| Comparison      | First list       | Second list |
| --------------- | ---------------- | ----------- |
| $13a$ with $4h$ | 13 copies of $U$ | 2 of $P$    |
| $4b$ with $3a$  | 8 of $V$         | 3 of $U$    |
| $b$ with $a$    | 2 of $V$         | 1 of $U$    |
| $8a$ with $3h$  | 16 of $U$        | 3 of $P$    |

The latest mark represents itself. The first list has a record label absent from
the second. The second can use another record label or $P$. This gives three
distinct representatives in every row. The two questions are for classification
after the records and reflections have been prepared.

## Does a third Entity weaken a pair?

There is a way to test
[screening](../../../gravity_from_similarity.md#5-let-a-third-body-have-a-say)
directly. Keep the same three material Entities. Put the probe at zero on a
line, place its two companions as shown below and release all three from rest.
Use the same preparation duration each time. Right is positive.

| Companion positions | Reading | Screening | Independent contributions |
| ------------------- | ------- | --------: | ------------------------: |
| $-R,R$              | $A$     |       $0$ |                       $0$ |
| $-R,2R$             | $B$     |     $R/4$ |                     $v-u$ |
| $R,2R$              | $C$     |     $R/2$ |                     $v+u$ |

Here $u$ is the isolated pull at $R$ and $v$ at $2R$. In the last row the nearer
companion halves the contribution from the farther one under screening. In the
middle row it lies on the wrong side to do that.

**Is $B$ halfway between $A$ and $C$?** Screening says yes. For the other seven
Rules the difference $A+C-2B$ is $3u-v$. Each gives $u>0$ and the fraction of
the separation contributed by a companion never increases with distance in these
resting preparations. Thus $v\le 2u$ and $3u-v>0$.

Adding the same background and multiplying by the same positive gain preserve
this test. It assumes that the two other Entities are the only material
companions affecting the Rule. An extra Entity that itself screens a pair can
change the answer.

Use distinct destinations throughout. For instance, $R\ge 2h$ suffices. Each
independent contribution has length at most $h/4$, so each Entity moves at most
$h/2$. For screening the two outer Entities in the evenly spaced arrangements
both move $R/2$ inward. With the companions at $-R,2R$ the three final positions
from left to right are $-3R/8,R/4,9R/8$.

## Limits

[OneRelease.lean](../checks/OneRelease.lean) evaluates the two ticks from each
Rule, checks that no two destinations coincide at either reading, verifies the
classification and checks the list comparison. All the positions on the line at
these readings are rational multiples of the gap from the starting point. The
[problem with smooth responses](../axioms/finite_decisions.md) for arbitrary
initial arrangements remains.

The eight-way test needs two individual Entities, an identified clock gap and
access to successive ticks. The table cannot be applied directly to atoms or to
a many-tick phase measurement. The
[proposal to consider all companions together](three_bodies.md) needs a third
body to distinguish it from its isolated-pair response.

There is also a [test without knowing the size of the gap](two_changes.md). To
check the calculations for both notes, run this from the repository root.

```sh
physics/gravity/notes/checks/check_counting_gaps.sh
```
