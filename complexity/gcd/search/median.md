# The exact read minimum for affine GCD procedures

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

Let L(N) count the ordered reduced positions through N. Consider procedures
whose placements are forced reflections or midpoints of existing individuals and
whose reads are ordinary or half-distance questions. The same prescription must
be correct on every commensurable input. We score runs through cutoff N.

**The minimum worst-case number of reads in this class is**

    R = ceil(log₂(L(N)+1)).

Two helpers suffice. The creation minimum for the whole elementary vocabulary is
two from N = 7 onward. Thus both minima can be attained together, with the read
claim limited to this class. At N = 5 it takes four reads in this class. A
[paired comparison](results/n5-r3.tree) using a placement with more than one
possible realization can do it in three. This is why the qualification matters.

## 1. What a read can distinguish

Normalize A, X and B in the proof to 0, t and 1. On any open interval left by
strict answers, each mark is an affine function of t with rational coefficients.
Both types of placement preserve this property. Every pair of marks has a fixed
order there. A reversal would require a collision at a rational input, which
must be handled even if unscored. Therefore the difference between the two
lengths in a read, with the appropriate multiplier, is also affine.

A nonconstant difference can vanish at just one t. It leaves two strict
intervals. A constant difference provides no split. After an isolated tie we
allow the procedure to finish for free for the purpose of the lower bound. A
report without further discrimination cannot succeed on an open interval by the
isolation argument in §3 of [the GCD paper](../the_cost_of_finding_the_gcd.md).
Parallel reads may be taken in sequence when counting reads.

Thus with zero reads an open interval can supply zero scored positions. With r +
1 reads it can supply at most one plus twice the capacity with r. This gives
2ʳ−1 at r. The argument allows unboundedly many placements between reads, even
with unlimited stock. To attain the bound, test the middle scored position and
recurse on the two strict groups. The larger group has at most half the old
count rounded down. The question is how to make an arbitrary such test legally,
without reading first.

## 2. Making every pivot available

The root median is 1/2 by symmetry, tested at X without placing anything. For
each subsequent pivot p/q, take d to be the binary length of q. These labels
determine a finite list of instructions for the investigator to write. The
Observer is given only the named roles.

Use the [two-helper construction](dyadic.md) to place W at −1 and Y at 3. This
is either the initial creation or a reset after a strict answer. Scan the digits
of q and p from the high end, padding p on the left. For every pair of digits u
and v,

1. Reflect B through Y into W and exchange roles. This makes Y become 2Y−1.
2. Add 2t if u = 1, using the two reflections of the dyadic construction.
3. Subtract 2 if v = 1, again using two reflections.

After j digit pairs the prefixes Q and P give

    Y = 1 + 2(2ʲ + Qt − P).

The growing offset keeps Y above 1 because P < 2ʲ, even for positions far below
the pivot. The same vacancy checks as in the dyadic construction apply. At least
one of the last two digits is set since p and q are coprime. Hence W is now
negative.

Take the midpoint of B and Y into W, exchanging roles, exactly d times. Each
midpoint M is forced by the two decisions MB = MY and 2 BM = BY. Each new Y lies
strictly between B and its previous position. On the first step the replaced
helper is negative, and on every later step it is above Y. Now

    Y = 3 + 2(qt − p)/2ᵈ.

Compare BY with twice BA. This is our one read. On a strict answer the idle
helper lies above Y and Y differs from 3, allowing both reset placements. On a
tie either report AX or XB when it is a unit, or reset W alone to −1 and use
[the unit construction](dyadic.md#3-from-a-tie-to-an-actual-unit). An empty
scored group uses the Euclidean handoff, so sensitivity to unscored inputs is
preserved. Every operation used to detect and to report a unit is counted.

## 3. What did those last two reads cost?

Every pivot after the root costs two setup placements, d doubles, d midpoints
and two reflections per set bit. The nontrivial report uses one extra reset and
D(i,j) + 2 placements as in the dyadic construction. Each placement costs two
imposed decisions. Only the first two add creations. This gives an upper bound
of O((log N)²) total work.

|      N | Minimum affine R | Median F | Median W | Dyadic R | Dyadic F | Dyadic W |
| -----: | ---------------: | -------: | -------: | -------: | -------: | -------: |
|     64 |               11 |      650 |      663 |       13 |      266 |      281 |
|    256 |               15 |    1,194 |    1,211 |       17 |      362 |      381 |
|  1,024 |               19 |    1,914 |    1,935 |       21 |      458 |      481 |
|  4,096 |               23 |    2,750 |    2,775 |       25 |      554 |      581 |
| 16,384 |               27 |    3,754 |    3,783 |       29 |      650 |      681 |

At the last cutoff a read would have to cost 1,552 times as much as an imposed
decision to make these two procedures tie in worst-case price. This comparison
is exact for these procedures. **We have no lower bound requiring the extra
3,104 decisions.** Finding the minimum F or W at the optimal affine R,
especially with only two helpers, remains open.

## 4. Checks

[Median.lean](Median.lean) builds on [Dyadic.lean](Dyadic.lean). It checks the
growing offset, safe midpoints and reset, comparison signs, the unit
construction, uniqueness of a nonconstant affine zero and the exact capacity
recurrence with median splits. The reduction from arbitrary histories in this
class to the recurrence uses the interval argument above. These checks do not
formalize the compiler.

[The compiler](dyadic.hpp) sorts fractions by cross multiplication. The
[large-run counter](median-cost.hpp) independently generates them in order. From
consecutive a/b and p/q it advances to (kp−a)/(kq−b) with k the integer part of
(N+b)/q. The determinant stays one and the next denominator is the largest in
its congruence class at most N. As in [the cost comparison](trends.md), this
excludes any intervening scored fraction. The counter checks the count against
the direct enumeration. [The replay manifest](results/medians.csv) records
symbolic checks through 64 at selected cutoffs. Numerical execution checks all
cutoffs through 128.

```sh
make -j3 check
make check-lean
./build/gcd-search 16 --median --quiet --run 21 24 --save build/median.tree
bash medians.sh > build/replay-medians.csv
cmp results/medians.csv build/replay-medians.csv
```
