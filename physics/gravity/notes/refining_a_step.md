# Can the next present finish part of the previous one's work?

_Research notes, December 20, 2026_

Release two Entities from rest, two ruler gaps apart. Repeat the experiment with
the same two Entities. This time bring them a little closer together **two ticks
before release**, then put them back. Leave them still for the last tick.

Should their first free steps be the same?

They are the same under the [Rule using equal shares](equal_shares.md). That
Rule consults the present separation and continues the previous step. Both are
identical in the two experiments. An earlier position can matter if each
successive mark lets the Observer refine an earlier comparison.

## A Rule with a memory

Suppose that on each new present the Observer does two things.

1. For the present separation, use the smallest number of equal proper parts
   that makes each part at most one ruler gap long. Apply the
   [fraction for that count](equal_shares.md#one-possible-rule-that-the-observer-can-carry-out).
2. For every earlier recorded separation, halve the measuring interval used for
   it last time. Work out the improvement in the fraction. Add **only that
   improvement** to the fraction of the present line that each Entity moves
   toward the other.

Thus the old records tell the Observer how much to add. The present positions
determine the direction and the line of which to take a share. Choosing that
line, the halving schedule and the response to improvement are physical
hypotheses. They use no fitted coefficient.

## A difference we can calculate exactly

In the first experiment, keep the separation at two gaps throughout the
preparation. In the second use the following separations, in ruler gaps. Keep
the same center and line throughout. Treat the preparations as prescribed
positions, held against any pull until release.

| Reading                  | First experiment | Second experiment |
| ------------------------ | ---------------: | ----------------: |
| All earlier readings     |              $2$ |               $2$ |
| Two marks before release |              $2$ |             $7/4$ |
| One mark before release  |              $2$ |               $2$ |
| At release               |              $2$ |               $2$ |

At a separation of two gaps, finer comparisons give the same answer every time.
The fraction for each Entity is $1/[2(1+2^2)]=1/10$. In the first experiment
each therefore moves $1/5$ of a gap.

Now follow just the one record at $7/4$ gaps. It takes two whole gaps to cover
that distance. At the next reading it takes four half gaps. Both give an upper
estimate of two gaps. On the reading at release, seven quarter gaps suffice. The
estimate becomes exactly $7/4$. For that estimate the fraction is

$$
\frac{1}{(7/4)(1+(7/4)^2)}=\frac{64}{455}.
$$

The old record adds $64/455-1/10$ to the present fraction $1/10$. Each Entity
now moves $128/455$ of a gap. The ratio of the two inward steps, second divided
by first, is

$$
\frac{128/455}{1/5}=\frac{128}{91}\approx1.407.
$$

**The second pair moves about 41% farther on release.** This is a thought
experiment distinguishing two Rules. It requires control of individual Entities
and of their distances and histories in ruler units. We have no evidence from
the atom experiments for this particular memory.

## What is being refined?

Write $r$ for separation in ruler gaps. At age $k$, compare the old separation
with multiples of $1/2^k$ of the **latest** ruler gap. Put

$$
m_k=\max(2,\lceil 2^k r\rceil),\qquad
q_k=\frac{m_k}{2^k},\qquad
c_k(r)=\frac{1}{q_k(1+q_k^2)}.
$$

The two-part minimum is kept at each subdivision. $q_k$ is the resulting upper
estimate in whole-gap units. It decreases or stays the same at each refinement.
Consequently the fraction can only increase or stay the same. Set $c_{-1}=0$.

Call the present reading $t$, counting from zero at the first record. For a
single companion the fraction of the current separation to add to the previous
step is

$$
C_t=\sum_{k=0}^{t}
\left[c_k(r_{t-k})-c_{k-1}(r_{t-k})\right].
$$

Each term is rational. The comparison $2^k AB\le m\,PT$ can be made
[from the newest mark](equal_shares.md#can-we-ask-every-spatial-question-from-the-new-present).
Use the recorded $A,B$ and reflect the old $B$ through $T$. Put $2^k$ copies
each of $A$ and the reflection on the first list and $m$ copies of $P$ on the
other. Pad with $T$ to the same power of two. The old marks have height zero in
their recorded spatial positions. The same unused height above the clock is
available for the reflection. Visit each record separately using enough hand
stops for that tick. Each stage has finitely many records, comparisons and
Changes.

## What if nothing moves?

Hold the separation fixed at $r$ while measuring the step the restraint has to
cancel. Successive terms in the sum cancel in pairs. We obtain

$$
C_t=c_t(r),\qquad
r C_t\longrightarrow\frac{1}{1+r^2}.
$$

That is precisely the old two-projection length in ruler units. For $r\ge1$ the
estimate satisfies $r\le q_t\le r+2^{-t}$. The fraction of the limiting length
still missing is at most

$$
1-\left(\frac{r}{r+2^{-t}}\right)^3\le\frac{3}{2^t r}.
$$

For example, after 22 refinements it is below one part in a million for every
such held separation. No operation asks the Observer to finish an infinite
calculation. At every finite age the response still has jumps, as allowed by the
[finite-decision result](finite_decisions.md).

The cancellation above uses a fixed separation. A moving pair has different
arguments in the sum, and can give a different answer as the example shows. Each
contribution still points along the current line. Thus the
[constant area per tick](turning_points.md#2-from-two-steps-to-the-next-one) for
an isolated pair survives. This proposal leaves open the problem of sustained
shrinking of nearly circular orbits. It also requires retaining a growing
history and a way of handling coincident destinations.

## Checking the two preparations

```python
from fractions import Fraction
from math import ceil


def estimate(r, k):
    if k < 0:
        return Fraction(0)
    q = Fraction(max(2, ceil(2**k * r)), 2**k)
    return 1 / (q * (1 + q*q))


def inward(history):
    return history[-1] * sum(
        estimate(r, k) - estimate(r, k-1)
        for k, r in enumerate(reversed(history))
    )


first = inward([2, 2, 2, 2, 2])
second = inward([2, 2, Fraction(7, 4), 2, 2])
assert first == Fraction(1, 5)
assert second == Fraction(128, 455)
print(second / first)

for r in (Fraction(7, 4), Fraction(4, 3), Fraction(2001, 1000)):
    for age in range(23):
        step = inward([r] * (age + 1))
        assert step == r * estimate(r, age)
        assert 0 <= 1 - step * (1 + r*r) <= 3 / (2**age * r)
```
