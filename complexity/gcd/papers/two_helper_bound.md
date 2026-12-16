# What does it cost to save the last few helpers?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

Two helpers attain both the [minimum number of creations](two_helpers.md) and
the [minimum number of affine reads](median.md) for GCD, even together. Can we
minimize total work with those same two helpers?

**No, for all sufficiently large cutoffs in the affine class.** Put n =
floor(log₂ N). Every two-helper solver has a single run through N with

    R ≥ 2n − 5
    F ≥ 6n − O(√n)
    C = 2
    W ≥ 8n − O(√n).

[Four helpers](growth.md) suffice for worst work 7.574317 log₂ N + O(1) and five
suffice for 6.902145 log₂ N + O(1), rounding the upper coefficients upward.
Consequently a minimum-work affine solver must create **at least three** helpers
on some scored run for all sufficiently large N. We have no proof that three
suffice to minimize work, or that eight is the sharp coefficient with two
helpers.

The bound also improves the finite comparison. At N = 16,384 the minimum affine
work with any number of helpers lies **between 55 and 97**. Requiring at most
two helpers raises the lower bound to **61**. The earlier
[coefficient-spread argument](bisection.md#4-a-lower-bound-that-charges-the-same-run)
gave 54 in both cases.

## 1. Where does the extra work occur?

We use the protected A, X and B of
[the GCD paper](../the_cost_of_finding_the_gcd.md). The input is already
constructed. Each read compares two distances from a common point, with an
optional factor of two on one side. Each placement is a forced midpoint or
reflection, charging two imposed decisions. Creating a helper also costs one
creation. Both operands stay in place. A Change cannot refer to the old position
of its destination as a separate individual. Independent reads can be put in a
fixed order when counting work.

As before, a solver has to work on every commensurable input, and we score only
those with reduced arm sum at most N. Different prescriptions may be prepared
for different N. Neither the numbers nor the units below are supplied to the
Observer.

Measure the points at 0, p and q in units of the answer, with 0 < p < q and
gcd(p,q) = 1. Write t = p/q. An open history has a fixed order of individuals
and affine positions. The
[isolation argument](median.md#1-what-a-read-can-distinguish) requires a first
read that ties at just this input. Until then, discard questions whose answers
are constant on the current interval. Each remaining read either isolates one
position or continues with a strict answer.

Let m count placements through this isolating read and j count later placements.
The distinction follows the
[relationships paper](../../relationships/the_costs_of_construction_execution_and_verification.md#74-what-if-we-continue-the-construction).
We have to look at which useful points pass from one part of a procedure to the
next. In that paper a constructor can retain an endpoint of a final bisection
and immediately report a unit. Here the solver receives only three individuals.
When the read identifies t exactly, where is the unit it must report?

For example, take t between 1/4 and 1/2. The initial arm comparison gives the
upper limit. Reflect A through X to make Z at 2t, and compare twice AZ to AB to
get the lower limit. Reflect A through Z to make Y at 4t. The question at B
comparing twice BY to BA ties precisely at t = 3/8. In units of the answer we
now have points at 0, 3, 6, 8 and 12. **No two are one unit apart.** Change Y to
the midpoint of Z and B and report BY. Here a single placement suffices after
the tie. The question is how expensive that last part can be forced to become
even if the solver chooses a different search.

We will force, on one run with two helpers,

    m ≥ 2n − O(√n)    to distinguish sufficiently close positions
    j ≥  n − O(√n)    to supply the unit after the decisive answer.

These add because they count disjoint placements on the same run. Merely knowing
the instruction address for the correct answer can save neither charge. We allow
an arbitrary continuation at each tie.

## 2. One unrestricted helper coordinate

With at most two helpers, look at the state immediately after any placement. At
most one other helper Z survives. The just-placed point was made from 0, p, q
and possibly Z. Retain all four of those source positions in the proof, even if
the solver uses fewer. To reproduce the state we need only one placement from
those sources.

Starting from those four coordinates, every point after k placements has the
form

    (a p + b q + c Z) / 2ʰ

with integer coefficients and h the common number of midpoint steps. On
reflection, insert twice one row minus another. At a midpoint double all old
rows and insert the sum of the two operand rows. Even retaining every discarded
position, the spread of any one column at most doubles per placement. The same
holds after adding two columns first.

For a read, fix the order of its operands on the open history. The cleared
difference has row (A,B,G), a sum of at most three signed row differences. For
each of the columns of p, Z, and their sum, the initial spread is one. Therefore

    |A|, |G|, |A+G| ≤ 3 · 2ᵏ.

This uses the
[bounds paper's single-run method](../../bounds/how_to_find_bounds.md#74-what-can-one-input-force)
with a smaller system of coordinates at the point where the computation
continues.

## 3. What can a short continuation report?

Consider q > 6 and a run using at most two helpers. There must have been a
placement by the isolating read. Otherwise its nonzero input coefficient would
be at most three in magnitude. Replay just the latest placement as in §2. The
isolating equation is

    A p + B q + G Z = 0,      |A|, |G|, |A+G| ≤ 6.

If G vanished, isolation would give A ≠ 0 and q would divide A, impossible.
Eliminate Z by this equation. Multiplying the four source positions by G now
gives p coefficients 0, G, 0 and −A, with spread at most six.

Replay the one placement and the j later placements. The output is a difference
of length one. After clearing all midpoint denominators and choosing the sign,
it follows that

    a p + b q = d,     |a| ≤ 12 · 2ʲ,
    d = c · 2ʰ,        1 ≤ c ≤ 6,    0 ≤ h ≤ j+1.

The large coefficient built during the search has disappeared. This is where two
helpers matter. With another surviving position, the one tie could leave a
second useful coefficient available.

### 3.1. Count the exceptional numerators

Suppose j ≤ l. Put M = 12 · 2ˡ. For each q let z be the inverse of p modulo q in
the range from 0 to q−1. Multiplying the equation by z gives

    (dz + M) mod q ≤ 2M.

Distinct reduced numerators give distinct z. When M < q, the quotient of dz + M
by q is between 0 and d. For fixed quotient two distinct remainders differ by at
least d. Thus at most

    (d+1)(floor(2M/d)+1)

values of z work. If M ≥ q the same bound holds by counting all q residues. Sum
this expression over the **distinct** d = c · 2ʰ with 1 ≤ c ≤ 6 and 0 ≤ h ≤ l+1.
Call the sum E(l). Each d is at most M, so each term is at most 6M and E(l) ≤
432(l+2)2ˡ. This bound applies separately at each denominator. In particular,
the count of inputs with a short continuation is small even when the solver asks
arbitrarily many questions first.

## 4. A finite inequality for all three prices

Take the reduced positions with L ≤ q ≤ N and L > 6. For every denominator
remove all numerators passing one of the residue tests in §3.1. At least

    sum of φ(q) over L ≤ q ≤ N, minus (N+1−L) E(l)

remain, where φ counts reduced numerators. If this is at least 2ᵈ and 3 · 2ᵏ <
L, **one run** satisfies

    R ≥ d+1,     m ≥ k+1,    C ≥ 2,    and either C ≥ 3 or j ≥ l+1.

To see the read bound, write a leading one followed by the strict answers as
bits until the isolating read. Each string identifies at most one position. With
at most d reads including the tie there are only 2ᵈ−1 such strings. The m bound
is the
[denominator bound](bisection.md#4-a-lower-bound-that-charges-the-same-run).
With one helper every placement has to use original operands, so the latest
single placement would suffice to reproduce the read and q could not exceed six.
Finally, the two-helper case has to pay for the continuation by §3.

For nonnegative read, decision and creation prices r, f and c this gives the
following lower bound on maximum price with unrestricted stock in the affine
class.

    (d+1)r + 2(k+1)f + 2c + min(c, 2(l+1)f).

With a two-helper ceiling replace the minimum by 2(l+1)f. No part of this
argument sums maxima taken at different inputs.

### 4.1. N = 16,384

Take L = 12,289 and k = 12. There are 35,700,300 reduced positions in this
range. Here are four ways of applying the inequality.

|  l |  E(l) | Remaining, at least | Forced reads | Forced F if C = 2 |
| -: | ----: | ------------------: | -----------: | ----------------: |
|  0 |   333 |          34,336,332 |           26 |                28 |
|  1 |   818 |          32,349,772 |           25 |                30 |
|  2 | 1,932 |          27,786,828 |           25 |                32 |
|  3 | 4,444 |          17,497,676 |           25 |                34 |

The first row forces either (26,26,3) or (26,28,2) as componentwise lower bounds
on a run. The cheaper sum is 55. With only two helpers the last row forces at
least 25 + 34 + 2 = 61. These are lower bounds. The upper bound of 97 with five
helpers comes from [actual executions](trends.md).

## 5. Why a close comparison costs more with two helpers

The earlier slope bound forces roughly n placements to isolate a denominator
near 2ⁿ. To get a stronger bound, look at **two different questions that
separate very close inputs**. A solver might ask both using the same prepared
points. We need to bound the number of positions for which that can work.

### 5.1. Two cuts in one short sequence of placements

Divide the input interval into D equal half-open bins. In one bin follow a run
through its isolating read. For now consider runs with at most two helpers and
at most M placements through that read. Give a read the block number
floor(m′/s), where m′ counts placements so far and s ≥ 1.

At the start of a block, describe the live points just after the block's first
placement count is reached. Use the last placement again as in §2. This costs at
most one placement in the description. The block contains at most s−1 further
placements. In block zero the original inputs already suffice. The same Z works
for every read in the block. When Z is unnecessary we can use zero for it. On
this history Z = u p + v q with |u| ≤ 2ᴹ. Indeed reflection at most doubles the
actual spread of slopes, midpoint never increases it, and the origin stays
available.

Write H = 3 · 2ˢ. After substituting Z, a cleared question on the normalized
interval has the form

    f(t) = A₁ t + B₁ + G₁(ut+v),      |A₁|, |G₁| ≤ H.

Its slope has magnitude at most 2H · 2ᴹ. If its zero lies in the same bin as
p/q, then |f(p/q)| ≤ 2H · 2ᴹ / D.

Take a second such question g with a different zero. Eliminate Z by taking G₂ f
− G₁ g. If both coefficients of Z vanish, take f alone. The result is a nonzero
integer affine form at + b. Indeed the two functions are nonconstant with
different zeros, so they cannot be proportional. We obtain

    |a| ≤ A = 2H²
    |ap + bq| ≤ 4H² · 2ᴹ q / D.

This argument uses the zeros of two read expressions. Neither question needs to
tie at the tested input.

### 5.2. How often is that possible?

Choose an integer B with A ≤ B < q and 4H² · 2ᴹ N ≤ BD. The bound forces a ≠ 0,
since otherwise the nonzero bq would have magnitude at least q. Put d = |a|.
Then 1 ≤ d ≤ A and

    (dp + B) mod q ≤ 2B.

As in §3.1 at most 6B numerators per d can satisfy this. Remove at most 6AB
numerators per denominator. For every remaining position, **each block can
supply at most one distinct cut in its bin** on a run of the kind under
consideration.

### 5.3. Why do the cuts have to be in the bin?

Restrict to the remaining positions in one bin whose runs use at most two
helpers and isolate within M placements. In the read tree suppress answers that
are common to the current group. Retain each position's isolating read even when
only that position remains. Every retained question has a zero in the bin. It
either isolates a member or gives different strict answers on two members, and
the difference is affine on their common open interval. On a single path all
these zeros are different. A strict answer has already excluded the previous
zero from that interval.

There are at most K = floor(M/s)+1 blocks. Each path in this restricted tree has
at most K retained reads. The leading-one code of §4 bounds its population by
2ᴷ−1. Across all bins, at most D · 2ᴷ positions can finish the search this early
with at most two helpers. Selecting the group this way is a counting argument
about a fixed procedure. The Observer does not get to inspect the group or
suppress reads for free.

## 6. A simultaneous lower bound

Here is the finite test underlying the asymptotic result. Choose 6 < L ≤ N, B <
L and the parameters of §5. If 3 · 2ᵏ < L and

    2ᵈ + D · 2ᴷ + (N+1−L)(E(l) + 6AB) < sum of φ(q) over L ≤ q ≤ N,

then some run has

    R > d,     m > k,     C ≥ 2,
    and if C = 2, both m > M and j > l.

Indeed, remove the two sets of exceptional numerators. Among the survivors
discard the early two-helper runs of §5.3 and the runs with at most d reads. At
least one run remains. The different tests need not be independent. Subtracting
their individual upper bounds already suffices.

### 6.1. Choosing the parameters

For a power of two N = 2ⁿ choose s ≥ 32 with 20s ≤ n ≤ s². For n ≥ 1024 we can
use s = floor(√n)+1. Set

    L = N/4 + 1              d = 2n−6              k = n−4
    l = n−s                  M = 2n−8s             K = 2s
    D = 2^(2n−3s)            A = 18 · 2^(2s)       B = 36 · 2^(n−3s).

Here 2s is an upper bound on the number of blocks. We have A ≤ B < L and 4H² ·
2ᴹ N = BD. There are at least N²/16 reduced positions in the denominator range.
For a short proof write S(n) for the sum of φ through n, including φ(1) = 1.
Counting fractions by the common divisor of their numerator and denominator
gives

    sum of S(floor(n/i)) for 1 ≤ i ≤ n = n(n+1)/2.

Since 2S(m) ≤ m²+1, the terms i ≥ 2 contribute at most (3n²/4 + n−1)/2. For this
estimate bound the sum of 1/i² by 1/4 plus the telescoping sum of 1/(i−1) − 1/i
starting at three. Thus S(n) ≥ n²/8. Subtracting the upper bound for S(N/4)
gives the stated population.

The read count term is N²/64. The bin term is N²/2ˢ, at most N²/64. Finally

    E(l) + 6AB ≤ (432(s²+2) + 3888) · 2^(n−s) ≤ N/64.

The last inequality holds at s = 32 and persists because the polynomial factor
grows by less than two each step. The exceptional populations therefore cost at
most another N²/64. These three bounds total less than N²/16, as required.

### 6.2. Consequences for total work and prices

On the run from §6 we have R ≥ 2n−5. If the solver is limited to two helpers it
also has

    m ≥ 2n−8s+1,     j ≥ n−s+1,
    F ≥ 6n−18s+4,    W ≥ 8n−18s+1.

For a general cutoff use the largest power of two below or equal to it. The
lower bound applies to the procedure chosen for the larger cutoff because that
procedure must also solve the smaller test set.

**For every N ≥ 2^1024 the five-helper procedure beats every two-helper affine
solver on maximum work.** The simpler
[bisection upper bound](bisection.md#3-a-bound-on-every-input) through the next
power of two is 7(n+1)+6. This is less than 8n−18s+1 since n ≥ 20s and s ≥ 32.
The threshold is sufficient. The first cutoff where an extra helper pays remains
open.

The trade-off also holds for imposed decisions alone. The two-helper lower
coefficient of six exceeds both the four-helper coefficient of about 5.050 and
the five-helper coefficient of about 4.398. Even when reads and creations are
free, some extra stock eventually saves imposed decisions.

For fixed nonnegative prices the two-helper lower coefficient is 2r + 6f. To
compare it with the [five-helper price formula](prices.md), use the row that
wins at those prices. For example with f = 1 and r = 2, the lower coefficient is
ten. The five-helper upper coefficient is 30 / log₂ λ₃, about 9.41, so five
eventually wins for any fixed creation price. The same strict separation holds
for r/f below about 3.1532. This is the intersection of 2r + 6f with (8r + 14f)
/ log₂ λ₃, inside the interval where the three-doubling row wins. All five read
coefficients exceed two, so the difference crosses only once. Above that ratio
this lower bound leaves the comparison open.

With unit read and decision prices we can even let the price c of a creation
grow with N. Compare the two-helper lower bound including 2c with the
five-helper upper bound including 5c. A sufficient condition for five to win
eventually is c ≤ γ log₂ N for a fixed γ below (8 − 22 / log₂ λ₃) / 3, about
0.36595. This is a sufficient saving against every two-helper solver. The
[break-even price between four and five](prices.md) compares just two named
procedures.

These results concern execution in the affine class. Arbitrary placements can
leave several realizations, as in the
[small-cutoff search](../search/results/README.md). The leading lower
coefficient with unlimited helpers is still four. We have not excluded an
algorithm attaining it with three or more helpers.

## 7. Verification

Run `make check check-lean` in [the search directory](../search/README.md).

- [Handoff.lean](../search/Handoff.lean) proves the projection bounds,
  elimination at a tie and the short integer combination for a reported unit.
  [Residues.lean](../search/Residues.lean) counts possibilities by an injection
  into quotient and remainder ranges.
- [Population.lean](../search/Population.lean) proves the summatory identity,
  groups constant floor quotients and generates kernel-checked proofs of the two
  exact counts. [Tail.lean](../search/Tail.lean) proves the finite trade-off and
  the 55 and 61 bounds.
- [Near.lean](../search/Near.lean) eliminates a shared helper from two cuts.
  [Blocks.lean](../search/Blocks.lean) checks the counting argument on the
  restricted histories. [Density.lean](../search/Density.lean) checks the
  population estimate. [Leading.lean](../search/Leading.lean) proves the
  explicit simultaneous bounds and compares them with the
  [bisection recurrence](../search/Bisect.lean).
- [The execution test](../search/check-counts.cpp) separately reconstructs the
  tie and unit equations on 2,184 scored runs at N = 32 with q > 6. It checks
  dyadic, median, four guided prescriptions and mediant.

The Lean interface uses arithmetic records of runs and injective encodings of
histories. The reduction from the Observer's operations to those records,
including the availability of the last placement, the common helper within each
block and the suppression of nonbranching reads, is proved in the text. The Lean
code does not verify the C++ implementation.
