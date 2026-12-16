# Two helpers suffice for every GCD cutoff

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

In the elementary vocabulary of
[the GCD paper](../the_cost_of_finding_the_gcd.md), the minimum worst-case
number of creations on a constructed input is

    C(N) = 0    for N = 2 or 3
           1    for 4 ≤ N ≤ 6
           2    for N ≥ 7.

This minimizes C alone. The procedure below can be expensive in the other two
accounts. The [shorter algorithms](../search/results/README.md) are preferable
where available.

The lower bounds and the witnesses through six are in
[the search notes](../search/README.md#where-the-creation-minimum-changes). Here
we give the matching upper bound for all larger cutoffs. In particular, as N
grows the investigator can specify more instructions without paying for more
individuals on the run.

## 1. A comparison with any mediant

Use proof coordinates A = 0, X = t and B = 1. The only placement we need is
reflection. To reflect S through M impose MS = MY and 2 SM = SY as in the GCD
paper. This costs two imposed decisions. The first time a new role appears, also
charge one creation. Each later placement of that role is a Change. We keep two
helpers, W below A and Y above B.

Label a node of the prescription by two fractions

    a/b < t < c/d        with b c − a d = 1.

Start with 0/1 and 1/1. Write p = a + c and q = b + d. We will test the mediant
p/q. These integers describe which reflections to put in the prescription. The
Observer has no access to the numeric value of t or either arm. Only the answer
to the following question branches the prescription.

    At B, how does twice BA compare with BY?

We arrange that Y = 3 + 2(qt − p). Since Y > 1, twice BA is greater than BY on
the lower side of the mediant, equal at the mediant and less on the upper side.

### 1.1. Placing Y

The following are instructions in order. Every line in an indented pair uses the
result of the preceding line.

1. Reflect B through A to place W at −1. Reflect W through X to place Y at 1 +
   2t.
2. Repeat the following pair q − 1 times. Each pair adds 2t to Y.

       Reflect Y through A to place W at −Y.
       Reflect W through X to place Y at 2t − W.

3. Repeat the following pair p − 1 times. Each pair subtracts 2 from Y.

       Reflect Y through B to place W at 2 − Y.
       Reflect W through A to place Y at −W.

The final Y is 1 + 2qt − 2(p − 1), as required. None of these placements
requires observing whether some trial position was available.

### 1.2. Vacancy and Change

We have bp − aq = 1. Consequently

    (q − 1)a − (p − 1)b = b − a − 1 ≥ 0.

Since t > a/b and q ≥ 2, the final Y is strictly greater than 1 + 2t. Thus on
every subtraction the incoming Y exceeds 3. Each new W is strictly below −1
after the first pair of additions. Each new Y is above 1. Neither can collide
with the other or with an input point.

During the additions W moves down at each repetition and Y moves up. During the
subtractions the directions reverse. At the first subtraction the old W is 2t −
Y and the new W is 2 − Y, distinct because t < 1. At the next node the starting
placements −1 and 1 + 2t differ strictly from the previous W and Y. This also
covers a miss on the lower side. There are exactly two creations across the
entire sequence of probes.

## 2. Which interval comes next?

On a strict answer replace the upper endpoint by p/q if t is smaller, or the
lower endpoint if t is larger. Both new brackets satisfy the same determinant
identity. Their next mediant denominators are b + q and q + d respectively, each
greater than q.

For the termination proof alone, write t = m/n in lowest terms. Whenever t is in
the open bracket, the two integers mb − an and cn − md are positive. Hence

    n = d(mb − an) + b(cn − md) ≥ b + d = q.

The denominators increase strictly from 2 and cannot pass n. A tie therefore
occurs. The identity bp − aq = 1 makes p/q reduced, so the tie has p = m and q =
n. This proof never asks the Observer to find the reduced numerator or
denominator.

For a finite cutoff N, replace a node with q > N by the usual unscored handoff.
The bound proves no scored input can get there. Every other commensurable input
still receives an answer. The finite tree requires neither a loop counter in the
drawing nor an infinite construction.

## 3. The answer must be a distance

When p = 1 report AX. Otherwise the last subtraction has left W = −3 and Y = 3.
Choose two integers from the node label as follows.

| Condition | k     | l     |
| --------- | ----- | ----- |
| a odd     | b     | a     |
| a even    | b + q | a + p |

In the second row p is odd since bp − aq = 1. Both rows give l odd and kp −
lq = 1. Thus kt = l + 1/q > 1 and k ≥ 2.

- For even k reflect A through B to put Y at 2.
- For odd k reflect X through A to put W at −t, then W through B to put Y at 2 +
  t.
- Repeat the addition pair of §1.1 floor(k/2) times. This leaves Y at 2 + kt.
  Use the subtraction pair (l + 1)/2 times.

The result is Y = 1 + 1/q. Report BY. This is the greatest common measure in
proof units. Scaling back gives the required distance on the actual drawing.

The even start changes 3 to 2, and the first addition changes −3 to −2. The odd
start changes −3 to −t and 3 to 2 + t. In both cases at least one addition
follows. The first subtraction again changes W by 2 − 2t. All the subtractions
end above 1. This accounts for every Change and vacancy in the report procedure.

## 4. Cost and scope of the checks

A probe uses 2(q + p − 1) reflections and one read. The report when p > 1 adds
k + l + 2 reflections. Thus on one scored run, with the sum over the visited
mediants,

    R = number of visited mediants
    F = 4 sum(q + p − 1) + 2(k + l + 2) if p > 1 at the tie
    F = 4 sum(q + p − 1)                 otherwise
    C = 2
    W = R + F + C.

In particular R ≤ n − 1 and F ≤ 4n(n + 1). For the latter, sum 8(q − 1) over 2
through n and use k < 2n and l < 2p for the report. The input 1/n visits every
1/q from 1/2 through 1/n. Hence the maximum reads of this procedure through N
are exactly N − 1. It uses quadratically many imposed decisions in the worst
case. This is a price paid by this prescription. It gives no quadratic lower
bound for other two-helper algorithms.

[Mediant.lean](../search/Mediant.lean) proves the reflection paths, the
comparison and bracket argument, and the final report for arbitrary positive
coprime m < n in **GCDMediant.two_helpers**. Its normalized state allows a
reflection through an original point, enforces vacancy and a changed position,
and represents an unused slot by zero. The proof constructs the paths used
above. **Complete** records the existence of legal paths with the prescribed
probe value and recursive branches. The Lean theorem does not certify the C++
compiler or count its instructions. The fixed schedules and cost calculation are
given above.

[two.hpp](../search/two.hpp) expands finite prescriptions. Each returned tree
undergoes the same symbolic replay as the other candidates. For practical limits
on tree size the CLI expands these through N = 32. The mathematical construction
has no such limit. The [replay manifest](../search/results/mediants.csv)
preserves the costs and exact tree hashes at the cutoffs tested. Reproduce it
from the search directory.

```sh
./build/gcd-search 7 --mediant --save build/two.tree --run 10 25 --quiet
bash mediants.sh > build/mediants.csv
cmp results/mediants.csv build/mediants.csv
```
