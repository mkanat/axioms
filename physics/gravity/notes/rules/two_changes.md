# What if we don't know how long a ruler gap is?

> **[Proposed Rules](README.md)** · Two successive outcomes are compared under
> specific motion Rules, with the ruler scale unknown.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[One release](one_release.md) at a known separation in ruler gaps distinguishes
eight proposals. Suppose we can follow the two Entities at successive ticks, but
cannot compare our spatial ruler with the clock gap in advance.

We can still ask a particularly useful question after a small fall.

> As the Entities come closer, does the pull increase by more than an inverse
> square would allow?

## Watch two ticks

Release two individual Entities from rest at separation $R$. Watch one of them.
Call its steps $a$ and $a+b$ along the original line. Both Entities move, so the
separation after one tick is $R-2a$. Write

$$
t=\frac{R-2a}{R},\qquad q=\frac ba.
$$

Use a release with $0<a\le R/8$, so $3/4\le t<1$. This condition is on the
observed motion. For instance a start at least two clock gaps apart works for
all the proposals below except
[screening](../../../gravity_from_similarity.md#6-the-rule-at-any-reading). That
Rule always gives $a=R/4$ for an isolated pair.

Here is the result for four of the remaining proposals.

| How the pull changes | What could give this result?                   |
| -------------------- | ---------------------------------------------- |
| $q=t<1$              | The count stays the same in either finite Rule |
| $1<q<1/t^2$          | Smooth projection using present positions      |
| $q=1/t^2$            | Smooth inverse square                          |
| $q>1/t^2$            | The count decreases in either finite Rule      |

Only the smooth proposals can give a stronger pull **within** the inverse square
bound. This works even if they give the very same first step as one of the
counting proposals.

## Why is there a gap between the predictions?

The two smooth responses have the form $K/(R^2+s)$ with $K>0$. For the
[inverse square](original_ruler.md#the-proposed-rule) we have $s=0$. For
[the projection](gravity_and_the_present.md#how-would-that-make-anything-fall)
we have $s=h^2$, where $h$ is one clock gap. The common strength cancels.

$$
q=\frac{R^2+s}{t^2R^2+s}.
$$

This is greater than one. Adding the same positive quantity to numerator and
denominator brings the ratio closer to one.

For [counting gaps](counting_gaps.md) and [equal shares](equal_shares.md) the
first step is $R/d$. The denominator $d$ is $n^3$ for gaps or $n^3+n$ for
shares. Use the appropriate count for each Rule. Let $e$ be the next
denominator. Then

$$
t=1-2/d,\qquad b=tR/e,\qquad q=td/e.
$$

If the count stays the same we get $q=t$. If it drops, even the smallest drop in
the denominator is seven, from eight to one. But

$$
dt^3=d-6+12/d-8/d^2>d-6.
$$

So $e<dt^3$, which gives $q>1/t^2$. The jump takes the pull past the whole range
allowed by the two smooth responses.

## Could two proposed destinations coincide?

The signed separation after the second tick divided by $R$ is $2t-1-(1-t)q$. For
the smooth Rules it is at least $1/2-(1/4)(16/9)=1/18$. For either finite Rule
it is $2t-1-2t/e$. That is at least $5/16$ for $e\ge8$. When $e=1$ it is exactly
$-1$. The pair can exchange order, but no
[Rule for coincident destinations](sharing_a_step.md) enters this result.

## What about the other proposals?

- **Use the recorded pair.** On the second tick the
  [earlier separation](../traditional/early_rules/recorded_positions.md#the-geometric-choice)
  is still $R$, with no turn of the line. This gives $q=1$.
- **Repeat the motion first.** Take
  [equal shares of the line after persistence](equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first)
  using the count at the start of each tick. The second pull uses $(2t-1)R$ in
  place of $tR$. Without a drop we get $q=2t-1<t$. With a drop we get
  $q=(d-4)/e>1/t^2$ because $e\le d-20$ while $(d-4)t^2>d-8$. The final
  separation is $(2t-1)(1-2/e)R>0$.
- **Refine earlier comparisons.** Prepare the pair at rest from the first
  retained record at least two ticks before release. The
  [test with one older position](refining_a_step.md#could-an-arbitrarily-old-position-still-matter)
  uses the first fall to find the only possible refinement count. If there is
  one, change the oldest position in a second preparation. Only refinement
  predicts a different first free step.

The memory test also avoids coincident destinations. The bound on the first fall
implies $R/h>3/2$. On tick two the fresh fraction is at most $1/10$. The
refinements of the held separation telescope to at most
$1/((3/2)(1+(3/2)^2))=8/39$. Their sum is below $1/3$, so $b<tR/3$. The signed
separation is greater than $(2t-1-2t/3)R\ge0$.

## Can the Observer decide this with finite questions?

There is a subtlety in the table. Comparing $b/a$ with $1/t^2$ directly would
involve multiplying unknown lengths. We can avoid that operation.

1. Check for refinement as above. If that test required a second preparation,
   $a/R$ matched a specific **rational** fraction. Hence $t$ is known exactly
   even if the second preparation rules refinement out.
2. To test the finite proposals, find the first integer $d$ with $da\ge R$. The
   search ends since $a>0$. They require equality. The sequences $n^3$ and
   $n^3+n$ are disjoint for $n\ge2$ since $n^3<n^3+n<(n+1)^3$. So a match
   identifies which count to try and again gives a rational $t$. A count can
   drop by at most one. The first shrinkage $2R/d$ is at most $2nh/d<h$.
3. For rational $t$, all the ratio tests are comparisons of integer multiples of
   recorded steps. If the count dropped, we now know $e$. The two orders for
   shares give distinct predictions $(d-2)/e$ and $(d-4)/e$. Check the predicted
   value too.
4. If both searches missed, only the smooth and recorded projections and the
   inverse square remain. Equality of $b$ and $a$ selects the recorded
   projection. For the other two, release the same pair at $2R$ and compare four
   times its first step with $a$. The inverse square gives equality and the
   present projection gives more.

For a qualifying fall this takes at most two preparations. The last step needs a
new release only when the memory test needed none. The decision assumes one of
these proposals, exact comparisons, the same clock gap in both preparations and
no other influences. A measurement near a boundary may leave more than one
possibility. We still need access to individual ticks. This procedure cannot be
applied directly to a phase accumulated over a flight.

[TwoTickBand.lean](../checks/TwoTickBand.lean) checks the inequalities, the
collision bounds and the effect of changing the order.
[OlderRecord.lean](../checks/OlderRecord.lean) checks the earlier-position test.

## Replaying the test

[The exact arithmetic check](../checks/release_trials.py) generates the motion
from each of the seven remaining Rules. It sums the whole history for
refinement. The part identifying the Rule gets only $a/R$, $b/a$, the age of the
oldest record and the opportunity to request a second preparation.

The check tries 5,860 separations, including positions just to either side of a
change of count. For each it tries every age from two through thirteen. All
487,589 cases meeting the small-fall condition returned the generating Rule.
This tests the calculation against simulated motion. It supplies no experimental
measurements.

```sh
python3 physics/gravity/notes/checks/release_trials.py
```
