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
[paired comparison](../search/results/n5-r3.tree) using a placement with more
than one possible realization can do it in three. This is why the qualification
matters.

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
especially with only two helpers, remains open. A
[two-helper lower bound](two_helper_bound.md) does show that even with the
minimum read count, some run requires at least 6 log₂ N − O(√log₂ N) imposed
decisions.

## 4. Checks

[Median.lean](../search/Median.lean) builds on
[Dyadic.lean](../search/Dyadic.lean). It checks the growing offset, safe
midpoints and reset, comparison signs, the unit construction, uniqueness of a
nonconstant affine zero and the exact capacity recurrence with median splits.
The reduction from arbitrary histories in this class to the recurrence uses the
interval argument above. These checks do not formalize the compiler.

[The compiler](../search/dyadic.hpp) sorts fractions by cross multiplication.
The [large-run counter](../search/median-cost.hpp) independently generates them
in order. From consecutive a/b and p/q it advances to (kp−a)/(kq−b) with k the
integer part of (N+b)/q. The determinant stays one and the next denominator is
the largest in its congruence class at most N. As in
[the cost comparison](trends.md), this excludes any intervening scored fraction.
The counter checks the count against the direct enumeration.
[The replay manifest](../search/results/medians.csv) records symbolic checks
through 64 at selected cutoffs. Numerical execution checks all cutoffs
through 128.

Run the commands in [the search directory](../search/README.md).

```sh
make -j3 check
make check-lean
./build/gcd-search 16 --median --quiet --run 21 24 --save build/median.tree
bash medians.sh > build/replay-medians.csv
cmp results/medians.csv build/replay-medians.csv
```

## 5. How much can the same read budget save on placements?

The constructor **--guided** starts from a cheaper question. Keep Y = 2 + δ for
δ = qt−p at a dyadic center p/q and compare BA with BY. Start with only the
first two reflections of the dyadic construction. On the low side the next point
is 2Y−1. On the high side it is 2Y−3, using one subtraction of two after
doubling. Both results lie strictly between 1 and 3. These steps cost one and
three reflections respectively. At a nontrivial dyadic tie, doubling once takes
Y from 2 to 3 for the unit construction.

With r reads left, try that cheap question only if each strict group has fewer
than 2^(r−1) scored positions. If it fails this test, use §2 on the entire
remaining branch. Also go straight to §2 when a singleton would miss the
proposed question. The investigator makes these choices on the known list for
each history. Each strict child of an accepted cheap question still fits the
remaining capacity. At the switch the old Y is below 3, so the reset is legal.
If the switch comes right after the root, W is already −1. Omit that placement.
Otherwise W is strictly below −1 or above 1. The median procedure fits by §1.
This proves that the prescribed ceiling holds, including the case of the exact
minimum.

At N = 16,384 the following measured alternatives all use two helpers. Here the
separate maxima happen to be attained together.

| Read ceiling | Actual R |     F |     W |
| -----------: | -------: | ----: | ----: |
|           27 |       27 | 1,954 | 1,983 |
|           28 |       28 | 1,344 | 1,374 |
|           29 |       29 |   520 |   551 |
|           30 |       29 |   520 |   551 |

Allowing the 28th read saves 610 decisions. Allowing the 29th saves 824.
Consequently the 28-read choice never wins outright under any fixed positive
linear prices among these three. To beat 27 it needs a read price below 610
times the decision price, and to beat 29 it needs one above 824 times that
price. But with a hard ceiling of 28 reads it improves on 27. This is an example
of why price and ceiling questions deserve separate answers. All three figures
are upper bounds on the decisions necessary for those budgets.

The [guided replay manifest](../search/results/guided.csv) uses the minimum read
budget. The [cost tables](trends.md) call the four versions guided, guided1,
guided2 and guided3, according to how many reads are allowed above the minimum.
[Median.lean](../search/Median.lean) also checks the new placements and the
capacity test. The following commands generate prescriptions for two choices.

```sh
./build/gcd-search 16 --guided --quiet --save build/seven-reads.tree
./build/gcd-search 16 --guided --reads 9 --quiet --save build/nine-reads.tree
```
