# Which inputs cost the most as the GCD cutoff grows?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

The [finite calculations](reverse.md) suggest that a fifth helper saves more
work as N increases. For [doubling and bisection](bisection.md) we can now say
exactly how fast that saving grows. With the fifth helper, **different inputs
drive the three worst cases**, even in the leading term.

Each row gives a maximum through N, the reduced arm sum cutoff. Multiply the
coefficient by log₂ N and add a bounded error. Let Aᵢ = 2ⁱ + 1 and let λᵢ be the
positive root of λ² = Aᵢλ + 1.

| Maximum                           | Exact coefficient | Approximate | Doublings per phase on a witnessing family |
| --------------------------------- | ----------------- | ----------: | -----------------------------------------: |
| Reads R, either stock             | 6 / log₂ λ₂       |    2.524772 |                                          2 |
| Imposed decisions F, four helpers | 12 / log₂ λ₂      |    5.049544 |                                          2 |
| Work W, four helpers              | 18 / log₂ λ₂      |    7.574316 |                                          2 |
| Imposed decisions F, five helpers | 18 / log₂ λ₄      |    4.398366 |                                          4 |
| Work W, five helpers              | 22 / log₂ λ₃      |    6.902145 |                                          3 |

The creation maxima are four and five respectively once N is large enough. The
fifth helper saves about **0.672171 log₂ N** work up to a bounded term. With
unit prices for reads and imposed decisions, the break-even price of creating
that helper grows at the same rate. At a fixed creation price, five eventually
wins. A hard ceiling of four rules out that choice.

Adding the five-helper maxima for R, F and C overstates maximum work by about
**0.020993 log₂ N** up to a bounded term. This discrepancy grows without bound.
The table concerns two specific algorithms. For the minimum over all affine
procedures the lower coefficient bound is still [four](bisection.md), and we now
have an upper coefficient bound of 6.902145 rounded upward. With
[at most two helpers](two_helper_bound.md) the lower coefficient bound rises to
eight, above both work coefficients in this table.

[The joint result](prices.md) gives the sharp leading coefficient at any fixed
nonnegative prices.

## 1. Build inputs that attain the rates

Start at (1,1). To force a phase with i doublings, replace sorted arms (x,y) by

    (t, 2ⁱt + x)    where t = x+y.

For i = 2 this gives (2,9), (11,46), (57,239) and so on. Each pair remains
coprime. The [reverse calculation](reverse.md) shows that one forward phase
recovers the preceding pair. The reflected point lies at 2ⁱt − x, strictly
inside the last interval of width t. No earlier tie stops the descent.

For i ≥ 2, both endpoints of this interval and the reflected point are helpers.
In every subsequent phase the anchor and far endpoint are therefore helpers.
Four helpers require recreating a midpoint each time after the first phase. The
first phase retains a protected anchor. For k positive repetitions the counts
are

    R  = 1 + k(2i+2)
    F₅ = k(4i+2)
    F₄ = F₅ + 2(k−1).

The first phase uses four helpers by the first descending midpoint. The second
reflection at the top of the ascent uses the fifth when available.

Write αᵢ = 1/λᵢ = λᵢ − Aᵢ. In coordinates (total, shorter arm) one inverse step
sends (t,x) to (Aᵢt+x,t). Thus t + αᵢx is multiplied by λᵢ exactly. It stays
within a fixed factor of t. Choosing the largest k whose total fits N gives k =
log₂ N / log₂ λᵢ + O(1). Substitution gives the lower side of every row.

## 2. No mixture can exceed the stated rates

Use the smallest [reverse predecessors](reverse.md). Each preserves order in the
two arms, so replacing predecessors by these can only reduce the required input
size for a phase history. A near step takes (t,x) to (2t−x,t−x). A long step
uses the transformation above. Begin at (2,1) for equality. For a terminal long
phase start instead at the virtual (1,0) and apply a full long step. Its arms
(1,2ⁱ) are smaller than the least actual terminal pair (1,2ⁱ+1), and its full
budget covers the tie. Count the initial read once.

Here are three quantities P that grow fast enough at every inverse step. For
each row use the stated multiplier on t + αᵢx, and one elsewhere.

| Budget                               |  i |  d | Multiplier         |
| ------------------------------------ | -: | -: | ------------------ |
| Five-helper work excluding creations |  3 | 22 | 1                  |
| Reads                                |  2 |  6 | 0.98 when 5x > t   |
| Five-helper imposed decisions        |  4 | 18 | 0.995 when 18x < t |

For a step with budget v, the inequality is

    P(new)^d ≥ λᵢ^v P(old)^d.

To check it put z = x/t in [0,1/2]. Before the multipliers the growth ratio on a
long step of index j is (Aⱼ + z + αᵢ)/(1 + αᵢz). On a near step it is (2 − z +
αᵢ(1 − z))/(1 + αᵢz). Include the new multiplier divided by the old. Clearing
the positive denominator leaves linear inequalities on each piece. These lower
bounds on the resulting ratios suffice.

| Budget    | Near | j = 1 |  2 |     3 |     4 |    5 |     j ≥ 6 |
| --------- | ---: | ----: | -: | ----: | ----: | ---: | --------: |
| Work      |  1.4 |     3 |  5 |    λ₃ | 16.68 |   31 |  0.9 · 2ʲ |
| Reads     |  1.4 |     3 | λ₂ |     9 |    16 |   28 |  0.9 · 2ʲ |
| Decisions |  1.4 |     3 |  5 | 9.083 |    λ₄ | 32.1 | 0.96 · 2ʲ |

The charges are (3,1,2) for a near step and (6j+4,2j+2,4j+2) for a long one, in
table order. For the tail check j = 6 and then double the bound at each
increment. The d-th power of two covers the extra charge in each row.

Multiplication cancels all intermediate quantities. Since 0.98t ≤ P ≤ 1.1t, the
budget summed along the chain is at most d log₂(1.1 N / 0.98) / log₂ λᵢ. The
initial read and creations add bounded costs. With four helpers the decision
budget is at most twice the read budget in every phase. This gives the remaining
two upper bounds.

## 3. What was checked

[Growth.lean](../search/Growth.lean) checks the local inequalities with exact
arithmetic, their product along arbitrary chains, the reduction from the
arithmetic run relation, and the growth identity and coprime runs for repeated
phases. The conversion to logarithms and the argument about named helpers are
above. [The forward tests](../search/check-reverse.sh) compare the executable to
the formulas for 30 runs up to 128 phases. The arithmetic formalization does not
verify the C++ implementation.

Run the commands in [the search directory](../search/README.md).

```sh
make check-lean
make build/reverse
bash check-reverse.sh
./build/reverse --run 57 239
```
