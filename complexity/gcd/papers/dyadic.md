# Logarithmic GCD work with two helpers

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

We can simultaneously minimize worst-case creations and attain the optimal
**order** of worst-case work for any feasible fixed stock cap, using the
elementary questions of [the GCD paper](../the_cost_of_finding_the_gcd.md). We
preserve the three inputs and create two helpers. On the scored runs,

    C = 2
    R ≤ ceil(log₂(N(N−1))) + 1
    F = 2(C + U) = O(log N)
    W = R + F + C = O(log N).

Here U counts Changes. We minimize C for N ≥ 7 by the
[one-helper obstruction](../search/README.md#where-the-creation-minimum-changes).
Smaller cutoffs have cheaper solutions. The
[mediant construction](two_helpers.md) already attained the creation bound. Its
work on arms N−1 and 1 grows quadratically.

This is a family of prescriptions prepared for each N. It solves the problem on
every commensurable input and scores only inputs of reduced arm sum at most N.
Instruction storage and preparing the prescription are separate costs. In
particular, this result says nothing about the size of a single finite
controller for every N. It also leaves open the exact minimum work at large
cutoffs.

## 1. A moving comparison

Let A, X and B have proof coordinates 0, t and 1. No coordinate is given to the
Observer. The investigator labels a question by a fraction p/q at the center of
the open interval ((p−1)/q, (p+1)/q). Put

    δ = qt − p
    Y = 3 + 2δ.

Since −1 < δ < 1, Y is above B. Compare twice BA to BY. Equality means t = p/q,
a longer BY means t is higher, and a shorter BY means t is lower. The roles of
the two helpers may exchange between instructions.

Start at 1/2. Reflect B through A to place the idle helper at −1, then reflect
that helper through X to place Y at 1 + 2t. Add 2t to Y by reflecting it through
A into the other role, then reflecting the result through X into the active
role. Y is now 1 + 4t. All four targets are vacant and the idle helper is
strictly below −1.

A strict answer leaves half the interval. The next residual is 2δ + 1 on the low
side and 2δ − 1 on the high side. The two possible new values of Y are therefore
2Y − 1 and 2Y − 5.

1. In both cases reflect B through Y into the idle role. Exchange role names.
   This single placement suffices on the low side.
2. On the high side subtract 2 twice. Each subtraction reflects Y through B into
   the idle role, then reflects that result through A into the active role.

The double always places a point strictly above Y. The idle helper it replaces
is either below −1 or strictly between B and Y. When subtracting 2, the final
result exceeds 1, so the starting point exceeds 3. The intermediate helper is
below −1. Successive subtractions change it by 2. Each pair also changes the
active point by 2. Thus all the placements respect vacancy, even with respect to
the helper being moved. Each reflection uses the two simultaneous ties of §1 of
the mediant construction. We pay for both.

## 2. When one possible scored position remains

Write L for the lower endpoint of the current bin. The investigator knows its
scored positions from prior answers. With none left, use the Euclidean handoff.
When only the reduced p/q remains, and qL ≥ p−1, we can test p/q directly. We
leave powers of two to the regular halving sequence. A singleton still needs an
exact test because unscored positions can be arbitrarily close.

Two distinct scored positions are separated by at least 1/(N(N−1)). For
different denominators this follows by cross multiplication. For equal ones the
gap is at least 1/N. After h = ceil(log₂(N(N−1))) strict answers the bin has
width at most 1/(N(N−1)). It contains at most one scored position and satisfies
the guard qL ≥ p−1 for that position. A dyadic scored position would already
have tied. Thus h + 1 reads suffice.

For the exact test reset the idle role to −1 by reflecting B through A. Reflect
this new point through B to put Y at 3. Both targets differ from their old
positions because the last answer was strict. To construct 3 + 2(qt−p), scan the
digits of q and p in base two, most significant first and padded on the left to
equal length. These digits determine instructions at preparation time. The
Observer only performs the reflections.

Given the next digits u and v, double to 2Y − 1 as in §1, add 2t if u = 1, then
subtract 2 exactly 1 + v times. After the prefixes i and j we have

    Y = 3 + 2(it − j).

Every prefix has it − j > −1. Indeed the full pair has this property by the
guard and t > L. If the preceding residual were at most −1, doubling it and
adding ut − v < 1 would still leave it below −1. Consequently every subtraction
ends above 1. Turning from addition to subtraction changes the idle point from
2t − Y to 2 − Y, different since t < 1. These checks apply throughout the open
bin. Ask the comparison of §1. Both strict branches are unscored.

## 3. From a tie to an actual unit

At a tie Y = 3 and t = p/q in lowest terms. If p or q−p equals one, report AX or
XB respectively. Otherwise the investigator chooses k and l with

    kp − lq = 1,     l odd,     0 < k < 2q,     0 < l < 2p.

Take the inverse of p modulo q between 1 and q−1, then l = (kp−1)/q. If l is
even, p must be odd, so adding q to k and p to l gives the required pair.

Let i = ceil(k/2), j = (l+1)/2 and e = k mod 2. Apply the digit instructions of
§2 from Y = 3. Only on the **last** digit, double to 2Y − et by reflecting A or
X through Y, and subtract 2 one extra time. The result is

    Y = 2 + (2i−e)t − 2j = 1 + 1/q.

Report BY. The unmodified residual it−j = (1/q−1+et)/2 exceeds −1, so all
earlier prefixes are safe. The modified double also lands above its pivot. Its
last subtraction ends above 1. No branch uses the numerical value of an input to
decide on a reflection or a report.

## 4. Costs and lower bounds

For positive integers i, j write D(i,j) for three times their maximum binary
length plus twice the total number of ones in their binary expansions. Count
placements on a path as follows.

- Start with four.
- Add one per low transition and five per high transition to a dyadic question.
- For a direct singleton test add 2 + D(q,p) instead of a dyadic transition.
- For a nontrivial unit report add D(i,j) + 2.

There are at most h−1 dyadic transitions. With b the binary length of N, i ≤ q ≤
N and j ≤ p ≤ N, each D is at most 7b. Thus there are at most 4 + 5(h−1) + 2(2 +
7b) placements. This proves the stated logarithmic bound.

For any fixed stock cap s ≥ 5, the work lower bound of §3.3 of the GCD paper
applies even to procedures using off-axis placements. The same order follows for
worst-case U and F in the elementary vocabulary. Between successive placements
we can delete repeated reads along a history by taking their known branches.
This preserves every possible report and placement. With s named points there
are at most K = 2s³ distinct elementary questions per block, including both
scales. There are at most c + u + 1 blocks with budgets c and u for creations
and Changes. Substituting this read bound into §7.1 gives

    L(N) ≤ 3^(K(c+u+1)) 5^(1+(2+c)(c+u)).

Here L(N) counts scored positions. Since L(N) ≥ N−1 and c ≤ s−3, we need u =
Ω(log N), and every Change costs at least one imposed decision. Hence **W, U and
F each have optimal worst-case order Θ(log N) for every feasible fixed stock
cap** in this vocabulary. No straightness assumption enters that lower bound. A
growing stock budget is a different question. The argument also leaves open the
unrestricted minimum of reads alone.

## 5. Checks

[Dyadic.lean](../search/Dyadic.lean) checks the reflection paths with placement
counts, both strict transitions, the prefix guard and bit construction, the
bounded inverse and unit report, separation and the final probe. It checks the
substitution into the stock bound. The control-flow argument, deletion of
repeated reads and connection to the geometric counting theorem are in the text.
Lean does not certify the C++ compiler.

[The compiler](../search/dyadic.hpp) emits the actual two-decision placements.
[The manifest](../search/results/dyadics.csv) records symbolic replay of sampled
trees. [The larger comparison](trends.md) evaluates the same cost formulas.

Run the commands in [the search directory](../search/README.md).

```sh
make check-lean
make -j3 check
./build/gcd-search 16 --dyadic --quiet --run 21 24 --save build/sixteen.tree
bash dyadics.sh > build/replay-dyadics.csv
cmp results/dyadics.csv build/replay-dyadics.csv
```
