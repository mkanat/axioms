# Can six operations suffice through size five?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

Use the execution and charging rules of the
[GCD paper](../the_cost_of_finding_the_gcd.md). The nine scored positions
through size five are

    1/5, 1/4, 1/3, 2/5, 1/2, 3/5, 2/3, 3/4, 4/5.

Write L for the first four and H for the pair 2/5 and 3/5. Seven operations
suffice by the [returned prescription](../search/README.md). We show why six
fail. This argument concerns worst total work. It permits arbitrary legal
placements, including Changes, extra helpers and off-axis solutions. We can
serialize independent instructions in dependency order, retaining all their
charges.

## 1. What has to be observed?

Use the proof coordinates A = 0, X = t and B = 1. Initially every scored
position has a neighborhood of possible rational inputs. A successful direct
report has to eliminate such a neighborhood by §3.3 of the GCD paper. A legal
placement by itself eliminates no inputs. Even when some drawings disappear,
there must be a continuation from every earlier drawing. On a scored run there
is no uncharged handoff.

Consequently we can follow any allowed drawings at a scored position. If their
observed answers persist on a neighborhood, some further read must break that
persistence. We give the algorithm immediate success at any position where a
read could do so. We need only defeat this more generous test. In particular we
can ignore the cost of producing the answer once such a read occurs.

Before any imposed decision let the adversary put free helpers on the axis at
10, 100 and so on. A read involving them has a fixed answer throughout the
interval. We can defer charging their creations to the first imposed decision.
The only informative earlier reads are the cuts at a third, the midpoint and two
thirds. A fixed answer can be discarded, with its continuation taken directly.
Equivalently, if a fixed read has already been spent, the remaining budget is
smaller by one.

Free helpers added after the last imposed decision can also be ignored. Put each
new helper above A in a fresh perpendicular direction, farther than ten times
the diameter so far. An incident distance cannot give the answer. At an older
subject, a comparison involving the new helper is fixed. At the new subject, an
ordinary comparison of two old points gives the corresponding comparison at A by
the Pythagorean theorem. If one point is A the order is fixed. A factor of two
also gives a fixed answer. Remove these helpers in reverse order. This
simulation costs at most the original number of reads and works even for
unscored inputs.

## 2. Placements using at most one tie at a time

With the old points fixed, the choices for one new or changed point are an open
set, or a relatively open part of a sphere of positive radius or a perpendicular
bisector. See the
[one-decision argument](../search/README.md#one-imposed-decision). Vacancy,
strict comparisons and the requirement to change an old distance pattern are
open conditions. Work in sufficiently many dimensions, so a finite union of
proper intersections with other comparison surfaces cannot cover a relatively
open part. The model permits a fresh direction at each placement.

### 2.1. Why the two positions in H are special

At either position in H a sequence of placements with at most one tie per
placement admits a choice of drawings on which **every read persists locally**.
Here is a useful stronger induction. Keep the helpers affinely independent over
the original line. Keep every distance ratio at a common subject that is a power
of two locally constant whenever it has that value at the chosen input.
Initially the three lengths are proportional to 2, 3 and 5. None of their
distinct ratios is a power of two.

At a placement discard the old version of the changed point for the induction on
survivors. Its old distance pattern is still excluded. Avoid the old affine span
and every accidental power-of-two equality on the new locus. This is possible.
There are only countably many such tests and each proper equality has surface
measure zero. Alternatively, for a bounded number of steps start with enough
powers and add one to the exponent range needed at each preceding step. The
following checks show why the equalities that hold on the entire locus persist.

- At an old subject the equality describes a sphere centered there with radius a
  power of two times an old distance. Two such spheres can coincide only at the
  same center and with equal radii. This reduces to the induction hypothesis.
- At the new subject an ordinary equality describes a bisector. Coincident
  bisectors from two different pairs would need parallel segments. With the
  chosen independence this requires both pairs on the original line. Different
  pairs among three points have different midpoints.
- A nonunit ratio at the new subject gives an Apollonius sphere. Its center
  divides the line of the two old points externally in the square of the
  prescribed ratio. It cannot be a third old point. That would require a
  power-of-two ratio at that point on the original line. Two such spheres from
  different pairs could have the same center only on the original line, since
  the helpers are independent. The pairs would then share a point. For a sphere
  with center O and radius r, the two defining points are on the same ray from O
  and their distances from O have product r², by completing the square. One
  determines the other. Thus coincidence in this case also persists.

All remaining comparisons are strict at the selected drawing, hence persist for
the finite reads in question. The selected points extend continuously nearby.
For a sphere keep the direction from its center, for a bisector project the
chosen point onto the varying plane, and for an open constraint keep the point
fixed. The same argument works after earlier strict reads. This proves the
claim. In particular at least two imposed decisions are necessary on some run,
however many free creations are allowed.

### 2.2. A single variable helper

When all other points have fixed order on the axis and coordinates affine in t,
a single tie on Y gives a sphere with affine center and radius, or a bisector
with affine offset. A read that is forced to tie on this whole locus either
persists identically or can do so at only one position. Otherwise choose a
strict answer in a relatively open part. This gives at most one exceptional
position and two strict groups after one read. An imposed strict comparison
leaves an open set and can only reduce the number of forced ties. This reasoning
also applies to a Change after which the old position only excludes its own
distance pattern.

## 3. Finite tests for two ties on one helper

Write y for the axial coordinate of Y and v for its squared norm. A comparison
row is the triple of coefficients of

    a v + b(t) y + c(t).

Their degrees are at most 0, 1 and 2. A distance squared from Y to an axial
point P has row (1, −2P, P²). A squared distance between old points is a
constant in y and v. Subtract the two rows, multiplying the first by four for a
doubled length.

If no pair of imposed ties has a nonzero polynomial minor in the first two
columns, consistency on a neighborhood leaves at most one independent tie.
Otherwise choose any pair with nonzero minor d. At a regular input where d is
nonzero they determine y and v. Additional legal requirements cannot change
those values. They vary continuously nearby. Existence on nearby rational inputs
guarantees v ≥ y² there, including at a tangency. The perpendicular component
can be chosen continuously with length √(v − y²). Earlier distance exclusions
are open.

Grant success at every zero of d. At a regular input the read gap is the
three-row determinant divided by d. Only a zero of a **nonidentically zero**
determinant can break local persistence. The determinant has degree at most
three, so four distinct samples detect an identity. These tests use all
comparisons, even ones already asked.

Here are the finite calculations used below, in
[Bound.lean](../search/Bound.lean). All use exact integers. At t = p/n scale the
coordinates to 0, p and n. The three columns are thereby multiplied by 1, n and
n², which preserves all the zero tests.

| Lean theorem   | What the calculation excludes                                                                                                                                                                                                                                                    |
| -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| single_ties    | No single imposed tie on Y exposes either member of H or exposes both 1/5 and 1/4, even over all possible subsequent reads without a placement.                                                                                                                                  |
| four_positions | No independent pair of ties exposes all of L, even over all subsequent reads.                                                                                                                                                                                                    |
| free_helper    | The same exclusion holds for L with a further old point at 10, allowing it in every constraint and read.                                                                                                                                                                         |
| pair_checks    | One read after an independent pair can expose at most three of the nine and cannot expose both members of H. It cannot expose both 1/5 and 1/4 if the placement is possible at both. A pair possible at all nine misses at least one member of H even over all subsequent reads. |

For the single-tie test the read row has to be proportional to the imposed row,
including a zero row for an original cut. The three minors have degree at most
three. For the two-tie tests, couldPlace computes v and y by Cramer's rule after
multiplication by d. It checks v ≥ y² and excludes occupancy of the three
original points. It always accepts a rank drop. The rows include all 36 read
forms on four names, or all 90 on five. The finite tests are necessary
conditions. They make no assumption that a read exposing a position already
supplies its GCD.

## 4. One read after two constrained helpers

There is one more way to spend six units. Pay for two creations, three decisions
and just one read. With at most one tie per placement §2.1 already rules this
out. If only one role is constrained, the other can be put far away on the line
and the degree-three test gives at most four positions including a rank drop. A
free helper created last is covered by §1.

It remains to allow two ties on one role and a single decision on the other.
Name the roles Y and Z in the order of these two placements. If the second role
already existed as a free helper, put its old version far away on the axis.
Excluding the old distance pattern is an open condition. The following counts
concern a **single** final question fixed before any answers.

### 4.1. Two ties first

With independent ties on Y the old squared distances at regular inputs are
rational functions with a common affine denominator and numerators of degree at
most three, by §3. An old comparison therefore has at most three exceptional
regular positions. If the read involves Z, a strict placement constraint cannot
force a tie. A tie constraint must give the same sphere or plane as the read for
every permitted Z to tie.

Sphere centers are affine combinations of old points. Their squared separation
and the difference of squared radii are linear combinations of old squared
distances. Bisectors coincide if their normals are parallel and one midpoint is
on the other plane. The latter test is again linear in squared distances by
polarization. Parallelism is the vanishing of a two-vector Gram determinant,
quadratic in those distances. After clearing denominators every required
equality has degree at most six. If they are all identities the answer persists.
Otherwise at most six regular positions and one rank drop are possible.
Dependent ties reduce to §2.1.

### 4.2. Two ties second

Parameterize Y by its direction on the first sphere, its transverse coordinates
in a bisector, or its entire position for an open constraint. For a fixed
parameter the coordinates are affine in t. This uses only the fixed order of the
original axial points and any old free helper. At each scored position the
admissible parameters contain a relatively open set.

We will use polynomial conditions on t and these parameters. If a condition must
hold for every admissible parameter at a position, it holds for **all**
parameters there. A polynomial vanishing on an open piece vanishes on the entire
plane or sphere, for instance by rational parameterization of the sphere. Thus a
condition that is not an identity can be tested by fixing any parameter at which
it is a nonzero polynomial in t. That parameter need not be admissible
everywhere. The degree in t bounds the number of positions where the condition
can be forced. Products of nonidentities remain nonidentities by the same
argument.

For a point Z with vector coordinate z write its row in the columns (‖z‖², z,
1). The degrees are again 0, 1 and 2, with several middle columns. Off the
exceptional sets described below the permitted drawings vary continuously
locally and a strict read can be preserved. In particular, a strict answer on
any open piece defeats a proposed final read. The only useful alternative is a
forced tie.

- For two planes take a nonzero two-column minor of the normals. It has degree
  at most two. Where it is nonzero the intersection is an affine space. A read
  vanishing on it has row in the span of the two rows. A nonzero quadratic
  coefficient could not vanish there in sufficiently many dimensions. Every
  augmented three-column minor has degree at most four. If one is a nonidentity,
  multiply it by the chosen normal minor. At most six positions can force the
  tie or a rank drop. If all are identities, the tie persists off the rank
  drops. If the normals are always dependent, consistency leaves one plane.
- Otherwise take one sphere with center O and radius r. Eliminate the squared
  norm from the other equation, obtaining D · z = h with D affine and h
  quadratic. If D vanishes identically, consistency leaves just the sphere. In
  the remaining case form

      Δ = ‖D‖² r² − (h − D · O)².

  This polynomial of degree at most four is nonnegative on legal drawings. It
  vanishes at tangency and at every legal rank drop. Where it is positive the
  intersection is a positive-radius sphere in the plane. Subtract the
  appropriate multiple of the sphere row from the read. The resulting affine
  form vanishes on the intersection only if it vanishes on its affine hull, the
  plane. Thus the same three-column minors must vanish. If Δ and one such minor
  are nonidentities, their product has degree at most eight. If all the minors
  are identities, only the zeros of Δ can help.
- If Δ is identically zero, off a rank drop there is just the point

      z = O + D (h − D · O) / ‖D‖².

  Its coordinates have numerators of degree at most three. Use the sphere
  equation for ‖z‖². A read after clearing the common denominator has degree at
  most four. A nonzero component of D adds at most one exceptional position. If
  the read is an identity, only the latter exception remains.

The continuity used here follows by projection onto the moving affine
intersection or by carrying a sphere direction in its moving plane, and by the
displayed formula in the tangent case. Vacancy and strict conditions persist. In
every case at most eight of the nine positions can be covered. With just one
effective tie in the second placement, §2.1 applies. This completes the one-read
case.

## 5. Exhausting the possible first observations

Charge any earlier free creations when first needed. The choice of unhelpful
free locations can depend on the fixed prescription. For the test with one extra
axial point use 10 in the orientation of L. If a read of a distant helper was
used to choose the orientation, that fixed read already used up one action. For
the argument of §2.1 choose generic helpers instead. Before any constraint, a
free helper can be taken in a small open neighborhood of its distant position
without changing any fixed answers.

### 5.1. An original cut comes first

One strict side contains L or its reflection. Orient it as L. Five units remain.
Another cut leaves 1/5 and 1/4 together with at most four units. For that pair
the original cuts never distinguish them or isolate either. A creation and one
decision leave two reads on the same helper. The single_ties test excludes this.
A creation and two simultaneous ties leave one read, excluded by pair_checks.
Two successive single decisions on the same helper, or an extra free creation,
leave at most one read on a single surface, excluded by §2.2.

Now suppose we impose a decision before another original cut. With at most one
tie per placement the member 2/5 of L remains possible locally by §2.1. To use
two simultaneous ties we must pay at least one creation, two decisions and one
subsequent read. With one helper and no earlier decision, four_positions rules
out finishing by reads alone. Changing it again with one decision and reading
once cannot cover L. With a preceding single decision on that same helper only
one final read remains, again covered by four_positions. With two helpers the
extra one is free and only one read remains, excluded by free_helper. There is
no room for another earlier observation as well as a first decision and a later
pair of ties.

### 5.2. A placement comes before any informative read

A single final read cannot cover nine positions. For one constrained role use
§3, with other free helpers on the axis. For two constrained roles use §4. More
roles with constraints would leave fewer than two ties in any placement. The
same counts apply after unobserved Changes of the sole constrained role, since
only its last position enters the read. Earlier versions merely have to allow
the specified Change. At regular inputs the final two independent ties already
fix all its distances. With a last single tie choose earlier versions
continuously away from their possible rank drop, adding at most one exception
with the available budget.

Suppose there are at least two reads on a continuing branch. Two creations and a
pair of ties then use all the remaining work. At most one role is constrained,
and free_helper or four_positions excludes finishing by reads. If a second
creation is chosen only after earlier reads, it can help only if another
decision and read follow it. Placements with only single ties cannot break
persistence at H.

Consider therefore a first constraint on a sole helper Y. If at least two
decisions are spent before the first read, at most three units remain. With
every earlier placement on Y unobserved, either its current surface has at most
one effective tie or a pair of ties possible at all nine determines its
distances at regular inputs. In the latter case pair_checks leaves a regular
member of H unexposed by **any** reads. In the former case choose the persistent
drawing of §2.1. After a first read only two units remain. A single-decision
Change followed by a read on the original points and the new Y cannot expose
that member of H. The former pattern excludes only a closed set, and the earlier
drawing persists locally. No second creation can help.

There is one remaining possibility. Create Y with exactly one decision, then
read. The creation, decision and read leave three units. By §2.2 at most one
position can be given away at this read. Set aside any such position and choose
strict answers at the others, allowing an identically forced answer to be
treated as a single continuing group. Neither member of H can be set aside. At
each choose the generic drawing of §2.1. A group containing a member of H must
spend its last three units on a two-tie Change and a read. Otherwise the
persistent drawing defeats it, even with a second helper. By pair_checks this
one read cannot cover both members of H. They must enter different groups. Each
group can cover at most three positions by that same test. Including the
position set aside gives at most seven, short of nine.

These cases exclude six operations. Together with the checked algorithm this
gives **W(5) = 7**. Restricting any larger cutoff to these same nine positions
gives W(N) ≥ 7 for N ≥ 5.

The Lean file checks the finite tables, the determinant identities and the
degree and root bounds for three scalar columns. The geometric reductions and
the case analysis above are mathematical arguments in prose. Neither the entire
execution theorem nor the C++ implementation has been formalized in Lean.
