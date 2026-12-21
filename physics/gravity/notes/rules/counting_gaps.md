# How far does one Entity pull another?

> **[Proposed Rules](README.md)** · Keeping the separation within one gap and
> matching motion over a spanning interval are physical guesses.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Put two Entities at rest **two ruler gaps apart**. Let each take a step toward
the other. How would the Observer decide where to stop them?

Here is a proposal. Each moves an eighth of the way across. That leaves them one
and a half gaps apart. Can we get the eighth without looking up the strength of
gravity or putting an eight in the Rule?

## Within one gap

Take the [original ruler](original_ruler.md) as the starting pair of the time
ruler. Every new present gives us another copy of that gap. Call its length $h$.
We can still compare separations as small as we like.

Try a pair close enough that **one gap spans their separation**. Make three
decisions about what happens on release.

1. Each moves directly toward the other.
2. [Their Collection continues its previous motion](inertia.md). Here it stays
   where it was.
3. At the next reading the separation is the same as at release.

What can they do? The second decision keeps the midpoint fixed, so they have to
move equally far. If they stop anywhere short of exchanging places they end up
closer together. If they go farther they end up farther apart.

**They exchange places.** This works at half a gap, a whole gap or any
separation in between. We can keep the two Entities distinct during the
[exchange](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time).

Keeping the separation is a physical guess. It gives the pair something very
simple to preserve when it first moves. The space axioms also allow a pair to
move closer together.

## Two gaps

For a moment follow just one Entity. Keep its companion at the same distance and
in the same direction from it. We can imagine moving the companion along with
the first Entity. That way the contribution we are studying stays the same at
every tick.

Suppose it adds $a$ to the step on each tick. Start at rest.

| Reading interval | First step | Second step | Increase |
| ---------------- | ---------: | ----------: | -------: |
| One tick         |        $a$ |        $2a$ |      $a$ |
| Two ticks        |     $a+2a$ |     $3a+4a$ |     $4a$ |

When does the time ruler first span the separation? After two ticks. Now try a
companion at **half** the distance. One tick suffices. The two comparisons have
the same proportions.

Here is the second physical guess.

> Read the change of step at the first interval long enough to span the
> separation. Get the same change as in one tick with the separation divided by
> the number of ticks in that interval.

With one gap of separation the change is one gap, by the exchange. So at two
gaps we want $4a=h$. That gives $a=h/4$, **an eighth of the separation**.

We used a steady contribution to specify the Rule. For a free pair the first
step has exactly this size. On the next tick use the new distance.

## Any separation

Write $R$ for the distance to the companion. Let $n$ be the first positive count
for which $R\le nh$. We can picture the line between them divided into the
fewest equal parts that each fit in one gap.

Each step in the second block of $n$ ticks exceeds its partner in the first by
$na$. Adding those $n$ differences gives
[$n^2a$](original_ruler.md#what-does-the-second-reader-see). One part of the
line is $R/n$. It fits in one gap, so the exchange gives exactly $R/n$ in the
shorter experiment. The two guesses together require

$$
n^2 a = \frac{R}{n},\qquad
\boxed{a=\frac{R}{n^3}}.
$$

The square counts the ticks twice. The remaining factor of $n$ counts the parts
of the line. The cube would arise even if the whole experiment took place on a
line.

![The change of step rises along a straight line between whole gaps and drops just after each whole gap. The inverse square passes through the included endpoints.](../figures/counting_gaps.svg)

_Figure 1._ A filled dot includes the endpoint. For example, at exactly two gaps
the increase is $1/4$ of a gap. Just beyond two it drops to just over $2/27$.

At $R=nh$ the pull is $h/n^2$. At other distances the ratio to
[the smooth inverse square](original_ruler.md#the-proposed-rule) is
$(R/(nh))^3$. Since $R\le nh<R+h$, that ratio lies between $(R/(R+h))^3$ and
one. It approaches one at large distances. The jumps are real predictions of the
choice to use the **first** interval. The stronger
[comparison across all reading intervals](original_ruler.md#a-hypothesis-that-picks-the-inverse-square)
would rule this proposal out.

For the
[square](../traditional/strength/gravity_without_calibration.md#a-square) one
gap on a side the diagonal takes two gaps to span. Each endpoint moves $1/8$ of
the diagonal toward the other. Three quarters of it remains. The earlier choice
of [a share of one part](equal_shares.md) leaves four fifths.

## One question after the fall

Keep the two starting positions $A,B$ in the records. Form $Q=(A,(A,B))$, a
quarter of the way across. Release the pair from rest. At the next reading ask
the first Entity a question.

> Are you more similar to $A$ or to $Q$?

The eighth is halfway to $Q$. We predict a **tie** whenever it took two gaps to
span the separation. The earlier finite Rule would put the Entity a tenth of the
way across, closer to $A$.

![The first quarter of AB enlarged. An eighth of AB puts the Entity halfway from A to Q. A tenth leaves it nearer A.](../figures/quarter_question.svg)

_Figure 2._ The open marks come from the records. The solid dot is the first
Entity after one tick.

The same question has three possible answers under the new Rule. If one gap
sufficed, the Entity went all the way to $B$ and prefers $Q$. If it took three
or more gaps, the Entity went at most $1/27$ of the way and prefers $A$.

We can even ask from the latest mark $T$. Reflect the Entity's new position
through $T$ to get $W$. Ask $T$ about $(A,W)$ and $(Q,W)$. Both distances have
been halved, so the answer is the same.

## What the Observer does at a new present

Keep the
[working assumption about the present](gravity_and_the_present.md#what-happens-at-a-tick).
Use the latest gap $PT$ and the positions recorded at this reading and the last
one. For each material Entity, repeat its previous step and add the
contributions of every other material Entity once. In a drawing the proposed
step is

$$
v_i=(x_i-x_i^{\mathrm{old}})
  +\sum_{j\ne i}\frac{x_j-x_i}{n_{ij}^3},
\qquad n_{ij}=\left\lceil\frac{R_{ij}}{PT}\right\rceil.
$$

If the destinations are distinct, take those steps. If any agree, use
[the Rule for sharing a step](sharing_a_step.md) before moving. Record the steps
actually taken for the next tick.

The Observer needs no future marks. Compare $AB$ with one copy of $PT$, then two
and so on, stopping at the first success. The
[construction with a reflection](../axioms/constructions.md#can-we-ask-every-spatial-question-from-the-new-present)
also works at one. Put $W$ so $T$ is halfway between $B$ and $W$. Ask $T$
whether $(A,W)$ is at least as similar to it as $(P,T)$ is. The distances are
$AB/2$ and $PT/2$. For $m$ gaps use $A,W$ in one list and $m$ copies of $P$ in
the other. Fill both to the same power of two with $T$ and pair down.

All the resulting fractions are rational. We can
[clear denominators](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
and use existing records, even when the separation is irrational in ruler units.
The Observer still has to distinguish material Entities from the clock and
records. Persistence, addition of pair contributions and the two guesses about
their size are proposals for what the Observer does.

## How could we tell?

[One release](one_release.md) and a second tick can distinguish this Rule from
seven others. A [small first fall](two_changes.md) also lets us test it without
setting a particular separation in ruler gaps.

[Measurements at three distances](testing_the_count.md) can test the jumps
without a value for $h$. They can sometimes tell us how many gaps span a
separation. We have yet to determine that number for a laboratory source.

[CountingGaps.lean](../checks/CountingGaps.lean) checks the unique response to
the two guesses, the comparisons at the present, the motion in a drawing and the
tests. It uses [ReadingIntervals.lean](../checks/ReadingIntervals.lean),
[AtThePresent.lean](../checks/AtThePresent.lean) and
[SharedSteps.lean](../checks/SharedSteps.lean). The
[check script](../checks/check_counting_gaps.sh) also runs
[PairMotion.lean](../checks/PairMotion.lean). From the repository root run

```sh
physics/gravity/notes/checks/check_counting_gaps.sh
```
