# Finding the GCD by doubling and bisection

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

At N = 16,384 the best worst-case work among the seven direct procedures in our
[comparison](trends.md) before bisection was 137. We can reduce that to **97**
with five helpers, or **102** with four. The following construction uses the
elementary questions and protected inputs of
[the GCD paper](../the_cost_of_finding_the_gcd.md). It also yields a way to
compute its worst cases far beyond the range where we can run it on every input.

## 1. Keep the interval that contains the remainder

Take two adjacent arms. Compare them at their meeting point. When equal, report
either. Otherwise subtract once by reflecting the short endpoint across the
meeting point. Compare the two new arms. If equal we are done. If the other side
is now shorter, resume subtraction, keeping this answer.

Suppose the same side is still shorter. Call the old meeting point U. In proof
coordinates put U at zero, the new meeting point at s and the far endpoint at b.
The original lengths in this phase were s and b, and now 2s < b. All unused
points are outside this interval.

### 1.1. On the way up

Double s by reflecting U through the point at s. Keep the latest two scales z
and y, initially s and 2s. Compare twice Uy with Ub at U. If smaller, make the
next double, **overwriting z**. The first z was made by subtraction and is
available for Change. Each new double is between y and b. If a read ties, s
divides b. Recover a segment of length s as described below.

Otherwise we reach y < b < 2y, with y = 2ⁱs and z = y/2. Compare distances to z
and b at y. A tie means b = 3z and again s divides b. On a strict answer reflect
b through y, obtaining r = 2y−b. This is inside (0,y). The only point there
before this placement was z, which the strict answer excludes. The same answer
tells us whether r is in (0,z) or (z,y). A longer distance to z means r > z.

### 1.2. On the way down

Keep the two endpoints of the selected interval and r. Its width is 2^(i−1)s. No
other point lies inside. Compare the distances from r to the two endpoints.

- On equality r is already the midpoint. The endpoints are multiples of s. If
  the width was 2ʲs with j positive, r is also a multiple of s. Recover s on the
  left half.
- On a strict answer place the midpoint using the two midpoint ties. This is
  safe since r is elsewhere. Keep the half containing r.

Repeat until the width is s. The endpoints and r now give adjacent lengths d and
s−d with 0 < d < s. Start a new phase with these three points. The old endpoints
of every discarded half are exterior. This restores the starting condition.

For example, take arms 5 and 38. Doubling stops at 20, with 10 still available.
Reflecting 38 through 20 puts r at 2. Keep (0,10). Its midpoint 5 leaves (0,5),
and the next arms are 2 and 3. The point formerly at 5 was reused to make 20. We
can now put a helper at 5 again.

### 1.3. Recovering a unit on a tie

If the tie came during ascent or at the top, the interval (U,z) is vacant and
has width 2^(i−1)s. On descent the left half just obtained is vacant and has
width 2^(j−1)s. For a vacant interval of width 2ᵏs keep bisecting and take the
left half k times. Report the resulting segment.

The number of remaining halvings follows from the previous answers. For a cutoff
N the investigator writes these instructions on their branches, with the usual
Euclidean handoff wherever no scored position remains. The Observer has no
numerical counter, power, quotient or coordinate to inspect. This is a family of
prescriptions. The cost of writing them is separate.

### 1.4. Why it works

Reflection preserves the common measure since y is a multiple of s. The left
endpoint of every chosen interval is also a multiple of s. At the end, d is r
minus that endpoint. Thus

    gcd(d,s−d) = gcd(s,d) = gcd(s,r) = gcd(s,b).

An exact hit gives a multiple of s, hence s itself is the required answer. Every
nonterminal subtraction or completed bisection decreases the total length.
Commensurability gives termination. The placements are forced by two ties each,
and all Changed positions differ from the old ones. On the line, changing a
position must change its distance to at least one protected endpoint.

## 2. Why four or five helpers?

During ascent the active roles are U, b, z and y. During bisection the active
roles are the endpoints and r. Each new midpoint needs at most a fourth helper.
The only time a fifth could be needed is the placement of r while retaining z.
With four helpers, if both U and b are helpers, overwrite z with r. Recreate z
as the midpoint of U and y. This is safe since r differs from z. The old b is
exterior and its role is available.

An early version retained the short endpoint throughout, in order to report it
immediately on a tie. This leaves an extra possible collision. In a trial
through 16,384 it needed up to six helpers, 39 reads and 58 imposed decisions,
with worst work 102. Releasing that endpoint and recovering a unit on a tie
saves a helper and avoids the extra collision question. The comparison tables
use the latter procedure.

## 3. A bound on every input

Write P for placements, so F = 2P and U, when used as the Change count, is P−C.
Charge one initial read. Each continuing phase pays for the orientation at the
next meeting point.

| Phase                          | Additional R | Additional P with five helpers | New total |
| ------------------------------ | -----------: | -----------------------------: | --------: |
| s < b ≤ 2s                     |            1 |                              1 |         b |
| 2ⁱs < b ≤ 2^(i+1)s, continuing |         2i+2 |                           2i+1 |         s |

The long phase pays one subtraction, i doubles, one reflection and i−1
midpoints. It reads once after subtraction, i times on ascent, once at the top,
i−1 times on descent and once at the new meeting point. A terminal long phase
costs at most 2i+2 reads **including** the starting orientation and 2i
placements. Recovery on a tie uses no more placements than the remaining
descent. Four helpers can cost one extra midpoint.

With five helpers the short phase costs three excluding creation. It reduces the
total by a factor at least 3/2. The long phase costs at most 6i+4 and reduces
the total by a factor at least 2ⁱ+1. For i ≥ 1,

    2^(6i+4) ≤ (2ⁱ+1)^7
    2^(6i+6) ≤ (2ⁱ+1)^8.

Check i = 1, 2, 3 directly and use 6i+4 ≤ 7i for larger i. The short phase
satisfies both bounds since 8 ≤ (3/2)^7. Multiply over the run, ending at the
common measure. Including the first read and all creations gives

    Five helpers     W ≤ 7 log₂ N + 6
    Four helpers     W ≤ 8 log₂ N + 5.

[Sharp growth rates](growth.md) give the exact leading terms and matching input
families.

[Bisect.lean](../search/Bisect.lean) checks the scale, descent and GCD
identities, termination of the arithmetic recurrence, phase budgets and the
multiplicative bounds. The argument about vacancy and allocation of named roles
is above. [The compiler](../search/bisect-compiler.hpp) merges executions by
answer history and rejects conflicting instructions.
[The manifest](../search/results/bisections.csv) records symbolic replay, with
both ceilings, at selected cutoffs through 128.

## 4. A lower bound that charges the same run

Now consider **any** procedure in the [affine class](median.md), allowing
unlimited stock. Every placement is a reflection or a midpoint, specified by two
decisions. Normalize A, X and B to 0, t and 1. On a fixed open history the
positions are affine in t. Clear denominators with one common power of two. The
spread of the integer slopes starts at one and at most doubles per placement. A
reflection extends the old range by at most its width on one side. A midpoint
doubles all old coefficients and inserts a sum within the new range.

An isolated tie is therefore an equation a t + b = 0 with nonzero integer a and
|a| ≤ 3 · 2ᴾ. The factor three allows the half-distance question. A reduced t =
p/q needs q to divide a. Every correct history must isolate the position by some
such read. With only one helper, every placement uses original points as both
operands. The current configuration then has the spread bound of just one
placement, however often the role changes. Thus q > 6 requires two helpers in
this class.

Restrict attention to the H scored positions with q ≥ T > 6. By the read
capacity argument, **some single run** must satisfy all three inequalities

    R ≥ ceil(log₂(H+1))
    F ≥ 2 ceil(log₂(T/3))
    C ≥ 2.

This gives a lower bound for any nonnegative prices, on one run. At N = 16,384
take T = 12,289. There are 35,700,300 such positions. This forces at least
(26,26,2) on some run, giving 54. Accounting for the points still needed to
[report the unit](two_helper_bound.md) raises the lower bound to 55, or 61 with
only two helpers. The minimum W in the affine class with any number of helpers
is therefore **between 55 and 97**. These bounds leave out arbitrary placements
that can have multiple realizations.

For example one can take T near N/4 to get W ≥ 4 log₂ N − O(1). Among all
ordered positive pairs through N per coordinate, the fraction with a common
divisor is at most the sum of 1/d² for d ≥ 2. That sum is at most 1/4 + 1/2 by
comparison with the integral from 2 onward. Removing the diagonal and keeping p
< q leaves at least (N²/4−1)/2 pairs. Discarding q < N/4 removes at most N²/32,
leaving order N² positions.

[Affine.lean](../search/Affine.lean) checks slope growth, divisibility and the
joint inequality using the [read capacity lemma](../search/Median.lean). The
interval reduction, one-helper observation and asymptotic counting argument are
in the text. [The test](../search/check-trends.sh) checks the population counts
with a separate totient sieve.

## 5. Run the procedures

Run the commands in [the search directory](../search/README.md).

```sh
make -j3 check
make check-lean
./build/gcd-search 32 --bisect --quiet --save build/five.tree
./build/gcd-search 32 --bisect --creations 4 --quiet --save build/four.tree
./build/gcd-search 32 --load build/four.tree --quiet --run 54 132
./build/reverse --run 1485 12043
```

The last command executes [both procedures](../search/bisect.hpp) directly on
positive integer arms with arbitrary-precision arithmetic. The reported segment
is checked against an independent GCD. The [reverse calculation](reverse.md)
finds the worst paths up to much larger cutoffs without expanding the trees.
