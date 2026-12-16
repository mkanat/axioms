# Searching for a minimum-work GCD solver

The input to the search is a cutoff N. The output is a prescription for the
Observer in [the GCD paper](../the_cost_of_finding_the_gcd.md). It must be
correct on every commensurable input. For example, 12 and 18 give N = (12 + 18)
/ gcd(12, 18) = 5. The solver receives the original three points. Reduction is
how the investigator classifies a run for scoring. The solver gets neither
factors nor the GCD.

Only ratios with reduced arm lengths p and q satisfying p + q ≤ N count toward
the budget. Choose separate ceilings for reads R, imposed decisions F and
creations C. The default objective W is the maximum **sum on a run**. The
component maxima can occur on different runs.

A different prescription may win at each cutoff. The program does not find one
prescription simultaneously optimal at all sizes. The prepared investigator of
§10.21 can use these optimum values when writing its tree. Knowing an interval's
value alone would not give the investigator the solver that attains it.

[GCD papers](../papers/README.md) ·
[Run record and saved algorithms](results/README.md) ·
[Replayed cost catalog](results/catalog.csv) ·
[Logarithmic work with two helpers](../papers/dyadic.md) ·
[The minimum reads for affine procedures](../papers/median.md) ·
[Why two helpers cost more work](../papers/two_helper_bound.md) ·
[Doubling and bisection](../papers/bisection.md) ·
[Worst cases through 2^128](../papers/reverse.md) ·
[Sharp growth rates](../papers/growth.md) ·
[Five worst-case price regimes](../papers/prices.md) ·
[Prices and trends through N = 16,384](../papers/trends.md) ·
[Native integer measurements](../papers/native.md)

## Build and run

Use C++20 with OpenMP, GMP including the C++ headers and library, and Z3. The
following uses the native Z3 headers and library shipped in the Linux Python
wheel. The search itself is C++. A system installation with the development
headers also works with just make.

```sh
cd complexity/gcd/search
uv venv .venv
uv pip install --python .venv/bin/python z3-solver==4.16.0.0
make -j2 check
make check-lean
./build/gcd-search 4 --jobs 8 --run 5 9
./build/gcd-search 5 --jobs 8 --seconds 15
./build/gcd-search 10 --construct --verify --quiet --run 84 126
./build/gcd-search 15 --construct --minimize C --verify --quiet
OMP_NUM_THREADS=8 ./build/sweep 256 > build/costs.csv
```

The Lean check uses the existing GCD project. The default C++ flags include
**-O3 -march=native**. Rebuild on the target machine or override CXXFLAGS when
distributing a binary.

### Why a larger N can cost more

Increasing N adds reduced positions to the search. At 5 there are nine. At 6
only 1/6 and 5/6 are new. At 7 all six interior sevenths are new. In general the
increment at n is the number of positive integers below n coprime to n, Euler's
totient. The search generates them by GCD, without prime decompositions.

An input that is easy to describe can still force a new instruction or another
helper. The search must cover all positions on a shared history with the same
continuation and check legality even on unscored inputs. One more unit of
allowed work can generate additional choices of role, comparison, placement and
subsequent branches. Factoring denominators can help enumerate a list. It does
not establish that two positions allow the same questions or the same reports. A
family indexed by prime factors is a different scoring promise unless it retains
the same positions together. The new obstruction at a seventh concerns how
positions can be distinguished.

### Choose the algorithm's costs

With no other limits, **--minimize C** also works without a work ceiling through
N = 128. The saved witnesses and [dyadic construction](../papers/dyadic.md)
attain the unconditional
[creation lower bound](#where-the-creation-minimum-changes).

For example, minimize total work with one creation, then ask how few reads are
possible with two imposed decisions and one creation. Save the resulting
algorithm and run it on actual lengths.

```sh
./build/gcd-search 5 --creations 1 --save build/one.tree
./build/gcd-search 5 --minimize R --decisions 2 --creations 1 --max-work 7
./build/gcd-search 5 --load build/one.tree --run 12 18
```

Every limit must hold on every scored execution of the **same** prescription. A
read debits R and W by one. A placement with k specified answers debits F and W
by k. Creating also debits C and W by one. Changing an existing helper leaves C
intact. The remaining allowances pass to every possible continuation.

- **--reads R**, **--decisions F**, **--creations C** and **--max-work W** each
  set an inclusive limit. Zero is a real limit.
- **--minimize W**, **--minimize R**, **--minimize F** and **--minimize C** try
  increasing values of one objective, keeping the other limits fixed.
  **--feasible** asks for any solution within the limits. For component
  optimization or feasibility, give a finite work ceiling or bound both F and C,
  except for the direct creation minimum above. With those two caps a read bound
  follows from §10.14. There are at most F + C + 1 blocks between placements and
  fewer than 2(3 + C)³ distinct questions per block. If the derived bound
  exceeds the integer range, supply a smaller explicit limit.
- **--save FILE** writes a checked tree by atomic rename. **--load FILE**
  requires the same N and checks the tree and requested budgets again. A replay
  certifies the upper bound. The negative search results are separate.
- **--checkpoint DIR** saves completed exclusions for each cutoff and budget.
  Run the same command again to reuse them. Use a dedicated, trusted local
  directory with one writer. Checksums catch damaged records and a truncated
  last record is ignored. These files save time. They do not certify an
  exclusion. Use a clean directory to reproduce a result independently.

- Use **--jobs J** to choose the OpenMP worker count. The default is at most 16
  workers. Start with a few workers if memory is limited.
- **--seconds S** sets a cooperative deadline for optimization and symbolic
  checks, including time already spent preparing the candidate. Construction and
  executing an example can outlast this deadline. Without limits the full search
  can run for a very long time.
- **--exhaustive** skips the short-work lower bound and the fast return of the
  constructed candidate. It retains the local impossibility tests below and the
  elementary cuts and gap obstruction in §§10.10–10.12.
- **--construct** only makes a candidate. Add **--verify** to run the symbolic
  checker on it. Full optimization always checks a winning tree before returning
  it. **--quiet** suppresses the tree.
- With **--construct**, **--minimize R**, **--minimize F** or **--minimize C**
  optimizes just the worst reads, imposed decisions or creations within the
  constructor's choices. In this mode the caps are checked on the result. Use
  the full search to find a different plan under the caps.
- **--run P Q** executes one allowed run on two positive integer lengths, even
  outside the cutoff. The simulator uses their positions to answer the solver's
  questions. It retains all earlier constraints as it selects one consistent
  history. A numerical GCD checks a direct report. The solver cannot read those
  integers.
- Exit 0 means the requested mode succeeded. Only an **optimum** line reports a
  minimum. Exit 2 leaves the search unresolved. Exit 3 rules out the stated
  limits in full search. Exit 1 indicates an error, including a failed
  standalone check. Solver uncertainty and interrupts never count as a proof of
  infeasibility.

### Spend more placements to save a read

These are actual alternatives. The final column is maximum work over complete
scored runs. A choice with fewer reads can cost more in both other columns. The
solver makes no claim that the extra charges listed here are the least possible
price for saving that read.

|  N | Saved tree         |  R |  F |  C |  W |
| -: | ------------------ | -: | -: | -: | -: |
|  4 | results/n4.tree    |  3 |  1 |  1 |  5 |
|  4 | results/n4-r2.tree |  2 |  6 |  3 | 11 |
|  5 | results/n5.tree    |  4 |  2 |  1 |  7 |
|  5 | results/n5-r3.tree |  3 |  6 |  2 | 11 |
|  6 | results/n6.tree    |  4 |  3 |  1 |  8 |
|  6 | results/n6-r3.tree |  3 |  8 |  4 | 15 |

For instance, ask for a prescription with at most three reads and two creations
at cutoff five, or run the saved one.

```sh
./build/gcd-search 5 --feasible --reads 3 --decisions 6 --creations 2
./build/gcd-search 5 --load results/n5-r3.tree --run 12 48
```

The idea in [paired.hpp](paired.hpp) is to recognize two possible input ratios
with one comparison. Suppose U, O and V are on the line at −d, 0 and 2d in proof
coordinates, with d positive. Impose two ties on Y, namely 2 YV = YU and 2 OV =
OY. They put the projection of Y at 7d/2 and give squared norm 16d². The
perpendicular component has squared length 15d²/4, so the new point is free of
all axial occupants. For a target T at coordinate b,

    4 YT² − YO² = 4 (b − 3d) (b − 4d).

Thus a single half-distance question at Y ties precisely when b is three or four
steps from O in the positive direction. [Bound.lean](Bound.lean) checks the
construction and the factorization in paired_placement and paired_read. The
Observer uses the specified ties and one read. Neither d nor b has to be
supplied as a number.

All three procedures first test the midpoint. On the left take A = 0, X = t and
B = 1. Use the reflected procedure on the right.

- At 4 put O at A, d = t and T at B. Reflect X through A and A through X to get
  U and V. Both a third and a quarter return AX.
- At 5 first test a third. Below it put O at X, d = t and T at B. The test now
  recognizes a quarter and a fifth. Reflect to obtain 2t and then 3t, and Change
  the first of these helpers into Y. Above a third reflect A through X and
  recognize two fifths by testing twice the remaining distance to B against t.
- At 6 reflect A through X to obtain P at 2t. Test twice PX against PB to
  recognize a quarter. Below a quarter take O at P, d = t and T at B,
  recognizing a fifth and a sixth. Above a quarter start from B toward P with
  step d = PB. Put O one step behind B, U two steps behind B and V at P. With T
  at X the test recognizes a third and two fifths. PB is the required measure in
  both cases.

For these placements and any other axial history, two independent ties can often
be checked without introducing extra nonlinear variables. The verifier solves
for the axial projection and squared norm by Cramer's rule. Multiply all
conditions by the square of the minor to check the parabola, every decision,
vacancy and Change. If the minor can vanish, use the general failure certificate
instead. Replay still includes every possible off-axis outcome.

### Search for a cheaper algorithm using reflections

```sh
./build/gcd-search 12 --line --reads 6 --decisions 6 --creations 2 --save build/twelve.tree
./build/gcd-search 12 --load build/twelve.tree --run 20 28 --quiet
```

[line.hpp](line.hpp) is a second restricted constructor. It tries increasing
work budgets with the given caps. Each mark is an affine expression in t known
to the investigator. A state consists of an open interval between cuts, the
ordered roles and their marks, and the remaining allowances. The constructor may
reflect one mark through another to create or Change a helper. It checks every
old mark for collision over the entire interval, including unscored inputs. For
an affine difference it suffices to check both endpoints. Exclude opposite signs
and simultaneous zeros. Each reflection must be followed immediately by a read
involving its result.

The order of the marks is fixed on the interval, so a read gap between lengths
is affine. Try cuts isolating a scored position at which a pair already has the
required separation. A tie reports that pair. Both strict groups must succeed
with the remaining allowances. With r reads this family can cover at most 2ʳ − 1
positions, since a cut accounts for one and leaves two smaller groups. This is a
restriction of this constructor. The paired comparison above shows exactly why
the same argument would fail for unrestricted placements.

The implementation tries up to two helpers, N ≤ 32, integer coefficients of
magnitude at most 32, work through 36 and 750,000 memoized states. It can stop
earlier with **--seconds**. A miss in **--line** mode returns 2 and supplies no
task lower bound. Every success is symbolically replayed. Full search also
considers these candidates at 7 through 19 before testing lower budgets. The
earlier **--construct** sweep remains reproducible.

### Run for an hour

```sh
bash campaign.sh build/hour 3600
tail -n 6 build/hour/events
```

The script uses GNU timeout and flock. It freezes a copy of the binary, runs
three searches concurrently and saves each completed answer immediately. The
first group uses 14 workers for increasing cutoffs in order of minimum W. Six
workers investigate individual limits. Four check constructive upper bounds and
then search larger cutoffs with limited creations. Change the job counts in the
script for smaller machines. The global deadline is shared. A solver can spend a
few more seconds shutting down.

Inspect the events file while the run is active. Each label also has its own
log, checkpoint directory for full search, a result file on completion and a
tree for each success. A long arithmetic call can leave the log unchanged until
a branch finishes. Repeating the command with the same build and directory
starts a fresh time allowance, skips finished jobs and resumes incomplete ones.
Start a new directory for a different build or set of experiments.

## Results from local runs

|  N | Lower bound | Verified upper bound | Max R | Max F | Max C | Max instruction rounds |
| -: | ----------: | -------------------: | ----: | ----: | ----: | ---------------------: |
|  2 |           1 |                    1 |     1 |     0 |     0 |                      1 |
|  3 |           2 |                    2 |     2 |     0 |     0 |                      2 |
|  4 |           5 |                    5 |     3 |     1 |     1 |                      3 |
|  5 |           7 |                    7 |     4 |     2 |     1 |                      5 |
|  6 |           7 |                    8 |     4 |     3 |     1 |                      6 |
|  7 |           7 |                   11 |     5 |     4 |     2 |                      7 |
| 10 |           7 |                   13 |     6 |     6 |     2 |                      8 |
| 15 |           7 |                   16 |     7 |     8 |     2 |                     10 |
| 32 |           7 |                   89 |    30 |    56 |     4 |                     59 |

The work bounds at 4 and 5 use the short proofs
[below](#why-four-actions-cannot-suffice-through-size-four) and in
[the six-operation analysis](../papers/six.md). The last four columns describe
the verified algorithm. They need not be individual minima. The default solver
uses proved lower bounds before attempting enumeration. A completed search for
an upper bound alone would not establish optimality.

Replay the saved trees through N = 12 without repeating the optimization.

```sh
for n in {2..12}; do
    ./build/gcd-search "$n" --load "results/n$n.tree" --quiet
done
```

For 4 the first two questions are independent. Ask X whether twice AX is less
than, equal to or greater than XB and vice versa. A tie identifies a third.
Between the thirds test the midpoint. Below the left third, create Y with twice
AY equal to AB. Ask whether twice AX equals AY. A tie means AX is one quarter of
AB and is the answer. Use the reflected procedure on the other side. Every other
feasible branch hands off to Euclid. Y can be off the line. The worst path has
three reads, one imposed decision and one creation. A single placement counts as
one instruction round with all of its actions charged. The program does not
prove minimum parallel depth.

At 5, below the left third, a strict miss below the quarter leads to a Change of
Y. Impose twice XY equal to XB. Ask whether twice XA equals XY. A tie identifies
a fifth. This path spends four reads, two imposed decisions and just one
creation. Once the constructor can reuse retired helpers for reflections too, a
long chain of subtractions need not keep creating points.

At 6 first ask the midpoint question. On the left side reflect A through X to
obtain Y. Ask whether twice YX equals YB to test a quarter. Below a quarter,
twice YA equals YB exactly at a sixth. Between a sixth and a quarter, Change Y
to test a fifth as above. Above a quarter use the two comparisons YX versus YB
and twice YB versus YX to recognize a third and two fifths. At two fifths the
answer is YB. Reflect this whole prescription on the right. The full search uses
this additional candidate. Its upper bound can be checked quickly with **6
--feasible --max-work 8 --creations 1**.

### What happens as the cutoff grows?

[sweep.cpp](sweep.cpp) builds four prescriptions independently at each cutoff.
The first minimizes worst work W. Its R, F and C columns give separate maxima
over runs. The three path columns give one actual breakdown of W. The final
three columns minimize each component in its own search. All four searches use
the original restricted constructor, so the additional test for sixths in the
full search does not enter this comparison. The sweep checks costs against
emitted trees. We also ran symbolic replay of the work winners at every cutoff
from 2 to 32.

At every cutoff from 2 to 256 the work winner attained all three component
minima in this family. The following pattern held from 7 through 256.

    R = N - 2
    F = 2N - 8
    C = 3 through 14, then 4
    W = 3N - 7
    instruction rounds = 2N - 5

At 15, input 1:14 takes (13,22,3) for 38 work. Input 4:11 takes (7,7,4) for 18
work. Adding the separate maxima would give 39. Each further subtraction on the
long outer branch costs one read and two imposed decisions once a retired helper
is available.

These are observations about the constructor. To see where its pattern fails as
a prediction of task cost, run Line.verify from
[the execution check](../check_construction.py) on every coprime positive pair
of sum at most N and take the maximum. The original doubling procedure first
used fewer reads at 21, tied again at 24, and used fewer reads from 25
through 256. It first used less work at 34 and fewer imposed decisions at 42. It
kept using six creations. The next two procedures in §§6.6–6.7 are also easy to
run. At 256 we measured the following profiles.

| Prescription     | Max R | Max F | Max C | Max work |
| ---------------- | ----: | ----: | ----: | -------: |
| Constructor      |   254 |   504 |     4 |      761 |
| Doubling         |    42 |   114 |     6 |      162 |
| Fixed X          |    31 |    42 |     4 |       76 |
| Switch after one |    30 |    42 |     5 |       77 |

The
[four-helper procedure](../the_cost_of_finding_the_gcd.md#66-can-we-do-it-with-four-helpers)
matches the constructor's maximum creations while improving all three other
columns. These additional algorithms run in [the simulator](../check_compact.py)
outside the constructor's search space. Compare them on individual inputs or
reproduce the
[cost table](../the_cost_of_finding_the_gcd.md#68-which-procedure-should-we-use).

```sh
python3 ../check_compact.py --run 34 21
python3 ../check_compact.py --sweep 256
```

## How the implementation works

[policy.hpp](policy.hpp) first builds an upper bound by dynamic programming. A
subproblem records the remaining reduced pairs, the active roles, the current
stock and which arm is known shorter from observed answers. It tries batches of
the three cuts, a reflection to subtract the shorter arm when its side is known,
and radius tests for quarters and fifths. A tie on a cut can finish immediately.
An empty group uses the unrestricted handoff. Subtraction preserves coprimality
and reduces the sum. Retired endpoints stay outside the new interval. The
constructor changes a retired helper when available. A radius helper can avoid
finitely many other individuals and its old distance pattern. The program
minimizes the selected maximum. It breaks local ties by work and then
instruction rounds. This part is intentionally much smaller than the complete
search.

[search.hpp](search.hpp) tests successive budgets as in §10.18. Each possible
first instruction becomes a task in a dynamically scheduled OpenMP search. Each
worker owns its arithmetic context. At a read all possible answers must succeed.
At a placement all outcomes continue together. Repeated reads between placements
are skipped. Independent actions can be tried in dependency order, preserving
total work. Below the candidate's price the search can use any allowed
placement, including strict constraints, free creations, changes to arbitrary
helpers and placements off the line. The first successful worker can stop its
peers. A negative result requires every alternative to have failed. A separate
traversal checks a returned tree, distributing the first read batch over workers
and recomputing its maximum charges.

[model.hpp](model.hpp) enumerates questions and simultaneous sets of decisions.
The symbols A, X and B name the protected roles. Y1, Y2 and so on are helpers in
creation order. A printed line such as 2*XA ? XB uses one half-distance
comparison. Batch labels give the signs in question order. A specification may
omit every decision about a new individual. A Change must specify at least one
decision and change the complete system. Duplicate specifications are redundant.
A requirement on survivors alone is already true or makes a placement illegal.

[geometry.hpp](geometry.hpp) uses exact nonlinear real arithmetic. The original
input is one variable t in (0,1). As in §10.15, a fresh vector can add one
perpendicular direction. Unchanged coordinates are shared. A proposed placement
is legal only if there is no rational t and reachable drawing with a failure
certificate from §10.19. The implementation uses the full drawing and all ties
in those certificates, avoiding the dimension compression and basis search used
to prove the asymptotic bound. The two reflection ties can be substituted
directly after checking vacancy.

The fast path in [screening.hpp](screening.hpp) handles a first helper and its
subsequent reads at a scored rational input. In the notation of
[the short proof](../papers/six.md#3-finite-tests-for-two-ties-on-one-helper)
each gap is affine in v and y. Include three strict vacancy inequalities. Each
lower bound on v must meet each upper bound, strictly if either is strict. Each
upper bound must also meet v ≥ y². The resulting one-variable conditions
intersect in an interval with open or closed ends. A floating square root only
suggests an integer square root, which must square back exactly. Unresolved
cases go to the real arithmetic solver. For denominators through 1000 the row
entries are bounded in magnitude by 5, 10000 and 5000000. Even the cross
products of the eliminated bounds fit signed 64-bit integers. Larger inputs and
long specifications bypass this calculation. Replay checks the full geometry
independently of this filter.

Only the original input must be rational. To find a promised witness the code
alternates exact real models with successive rational trials. Block irrational
algebraic values individually. A semialgebraic projection onto one coordinate is
finite or contains an interval. In the former case the models run out. In the
latter the rational trials eventually succeed. The rational-root bound and
continued fractions guard against a rational value represented by a root object.

To test a report, consider one rational input at a time. Remove a proposed pair
if **any** reachable drawing has the wrong squared separation there. Exclude
that input and continue the rational scan without resetting its position. If the
projection is infinite, every proposed pair must eventually fail by §3.3.
Otherwise all the promised inputs are exhausted. This includes inputs beyond N.
The implementation uses Z3's answers as trusted arithmetic results. It does not
export formal proofs of individual solver queries.

[run.hpp](run.hpp) executes the printed decisions. The Euclidean handoff
restarts with A, X and B. Before a reflection it tests eligible helpers for the
required midpoint relation with both questions from §5.2. An occupied target is
reused. Otherwise the reflection creates a new point. Every retired endpoint is
outside the shrinking interval. The fallback's actions are charged on the
example run even when that input is outside the search budget.

## Why four actions cannot suffice through size four

Here is the short-work obstruction used by the default lower bound. We need all
five positions 1/4, 1/3, 1/2, 2/3 and 3/4. A successful stopping record must
isolate its possible input positions as in §3.3. In particular a strict answer
that persists locally on an interval cannot finish. Any number of legal
placements without another observed answer still leaves that interval possible.

### Until the first imposed decision

Choose free helpers on the line at 10, 100 and so on, with A at zero and B at
one. Reads involving these helpers have fixed answers by §10.11. All other
informative reads compare t with a third or the midpoint. Optimistically allow a
tie to finish, and recurse on the strict sides. Charge a free creation only when
the first imposed decision is reached. This gives the solver extra freedom. If
there is a first imposed decision, at least two units have to pay for a creation
and that decision together. At least one read must follow.

### One imposed decision

Consider first a read after one imposed decision. There can be a further free
helper with only one read left. Choose it at a fixed distant position just as
before. Keep the original three points and any such free helpers on the axis.
One role Y can vary. If Y was changed it must also avoid the former distance
pattern. Distinctness and this exclusion are open conditions.

An imposed strict inequality leaves an open set. A tie involving Y gives a
sphere of positive radius or a perpendicular bisector plane. Indeed a comparison
at an old point fixes a radius. A comparison at Y between old points specifies a
bisector or a fixed ratio of two distances. Completing the square gives the
sphere in the latter case. Its center and radius vary affinely in t because the
old points have fixed order. We can take the ambient dimension at least three in
this argument.

A read can force a tie on this entire family at **at most one** input unless the
tie holds throughout the interval. A comparison on the axis reduces to equality
of affine lengths. For a read involving Y, a tie that holds on a relatively open
piece of the imposed sphere or plane must give the same sphere or plane. Two
centers and radii, or two plane offsets, agree at most once unless identical. An
open set in the ambient space cannot be contained in a tie surface. Whenever a
tie is not forced, choose a strict answer in a relatively open piece. That
answer persists locally as t varies, by continuity of these spheres or planes.
This argument continues to work after earlier strict answers, which only
restrict the open piece.

Thus one remaining read can finish at most one tested position. With two reads,
the first can isolate at most one and each strict side at most one more. A tie
identical throughout reveals nothing. If two decisions are spent in successive
placements with only one creation, the second placement changes the same helper.
There is only one subsequent read. The old helper's position merely excludes a
distance pattern, and the same open-piece argument applies. The old position
itself can vary continuously locally under its first specification.

### Two decisions in one placement

Only one read remains. With at most one tie, strict conditions leave the
previous argument intact. For two ties write y for the axial coordinate of Y and
v for its squared norm. Each equality, including a prospective read tie, has the
form

    a v + b(t) y + c(t) = 0

with a constant a, affine b and quadratic c. If the first two rows have
identically zero minor in the first two columns, they impose just one surface.
Each row has a nonzero normal at every interior input, and the placement has to
be consistent on every promised input reaching it.

Otherwise the minor is affine and vanishes at most once. Away from that
exception the two ties determine y and v continuously. Every relevant distance
is determined by these coordinates. A strict read answer persists locally since
the placement must be legal throughout the input interval. A tie requires the
determinant of the three rows to vanish. It has degree at most three. If
identically zero, the tie persists everywhere off the exception and cannot
isolate a regular position. Otherwise the three roots and the possible
exceptional position cover at most four inputs.

### Combining the bounds

With three units left at the first imposed decision we can cover at most one
position. With four, at most four. The function can_cover gives the solver
either this optimistic capacity or another original read, recursively. No first
cut can cover the five positions in four units. For example a midpoint cut
leaves a quarter and a third on each side. A third cut leaves the opposite
quarter with two more positions. The opposite quarter can never be isolated by
the original cuts, and after another read there is too little work left for a
constrained placement and a read.

[Bound.lean](Bound.lean) checks the finite obstruction, the determinant
calculation and the root count. The reduction from arbitrary executions to these
cases is the argument above. [tests.cpp](tests.cpp) checks the search, parallel
cancellation, projections with irrational exceptions, legal and illegal Changes,
the returned plans and the fallback. The C++ program is not a formally verified
implementation of the Lean recurrence.

## Other short continuations

The search uses the arguments of [the six-operation analysis](../papers/six.md)
locally as well. The following details specify when the tests apply.

- Reflecting A and B preserves the scored set and every charge. Only the initial
  instruction is reduced by that symmetry. If a creation with at most one tie is
  immediately overwritten, each allowed final position admits some earlier
  position with a different distance pattern. Fold the Change into the creation.
  With only one creation available, an initially unconstrained helper can
  likewise be deferred through the original cuts until its first constraint.
  Choose it sufficiently far to preserve the fixed observations and avoid any
  given subsequent pattern.
- A state may still admit a neighborhood of every live input even though
  particular drawings no longer vary continuously. Legal placements preserve the
  former property. A strict read preserves it whenever the selected drawings
  vary continuously. The code stops relying on this latter property at ties,
  rank drops or unsupported placements. An interval excludes an immediate
  report. A locally persistent strict answer excludes a last read.
- With one helper and no more imposed decisions, each live position still
  admitting a neighborhood needs an exposing read. For one remaining read it
  must be the same question for all. With two reads and independent ties, grant
  immediate success at each rank drop and each nonpersistent tie. The regular
  strict groups must each pass the one-read test. Signs come from the
  determinant divided by the minor. With two actions left, a single-tie Change
  and a read can add at most one position, so two or more positions still
  require the read-only test.
- If an unexposed member of H remains with a sole helper, another single-tie
  Change cannot reveal it. Without further creations it requires at least two
  decisions and a read. With only three actions left this covers at most four
  positions by the cubic and the rank drop. If instead a second helper receives
  one tie before a single read, §4.1 of the analysis gives at most seven
  positions for a rank-two first helper. For a single surface or an open set use
  the affine parameterization in §4.2 with the coincidence tests of §4.1. The
  degree is at most four. A free second helper before a Change can be put on the
  axis, giving §2.2. Thus eight live positions are already too many in this
  case.
- Before the first placement with four work and only one read, two positions
  require two simultaneous ties. With five work and at most two reads, five
  positions likewise require a first creation with two simultaneous ties. A
  single surface with two reads covers at most three. Two successive constrained
  helpers with one tie each and a single read have the degree-four bound just
  given. A free helper followed by two ties and one read has the cubic bound
  plus one rank drop. Spending an original cut after creating a free helper
  leaves only a single surface and a read on either strict side.

The proof files and the arithmetic solver have different roles. Lean checks
finite calculations used by the mathematical arguments. A successful tree goes
through the symbolic checker. A completed negative search also relies on the
enumeration and its pruning rules. No timeout or partial checkpoint establishes
such a negative result.

## Where the creation minimum changes

```sh
./build/gcd-search 7 --minimize C --quiet
```

For the elementary comparison vocabulary the minimum maximum number of creations
is determined for **all N**, allowing unlimited reads and Changes.

|   N | Minimum C | Witness                                                  |
| --: | --------: | -------------------------------------------------------- |
| 2–3 |         0 | Original cuts                                            |
| 4–5 |         1 | Radius tests                                             |
|   6 |         1 | Reflection followed by reuse                             |
| ≥ 7 |         2 | [Two-helper mediant procedure](../papers/two_helpers.md) |

**--bisect** builds the [bisection procedure](../papers/bisection.md) through
N = 256. It uses five helpers by default. Pass **--creations 4** to save one by
reconstructing midpoints. Use [reverse search](../papers/reverse.md) for the
worst cases of both versions, or execute them directly on large integers.

```sh
make build/reverse
./build/gcd-search 32 --bisect --quiet --creations 4 --save build/four.tree
./build/reverse --run 1485 12043
python3 choose.py 2^128 --reverse --vary C
```

**--guided** uses the same affine read minimum by default. Supply **--reads** to
give it a larger allowance. It tries cheaper dyadic steps whenever the remaining
groups fit. See [the comparison](../papers/median.md).

**--median** attains the exact read minimum for the class using reflections and
midpoints, through N = 128 in this implementation. See the
[proof and costs](../papers/median.md). Unrestricted algorithms can sometimes
use fewer reads with other placements.

**--dyadic** verifies two-helper prescriptions through N = 128. These use
logarithmic work and the minimum two creations for N ≥ 7.
[Replay hashes and costs](results/dyadics.csv) are available for selected
cutoffs. To compare the prices of the three costs on larger problems, use
[the price calculator](../papers/trends.md) with the measured procedures.

```sh
./build/gcd-search 12 --dyadic --quiet --run 15 21
python3 choose.py 16384 --prices 1 1 5
python3 choose.py 16384 --vary R
```

**--mediant** expands the general construction and verifies the resulting tree
through N = 32. The expansion limit pertains to the C++ tool. The
[general proof](Mediant.lean) is independent of this limit. For smaller cutoffs
**--minimize C** can choose less expensive plans using the same number of
creations. The [replay manifest](results/mediants.csv) gives the three costs
separately along with the hash of each tested tree. The two-helper upper bound
trades work for a fixed stock.

At four a quarter cannot be identified with just the original cuts. The new
lower bound for seven and above strengthens the cutoff in
[§7.5 of the GCD paper](../the_cost_of_finding_the_gcd.md#75-can-a-single-helper-suffice-if-we-allow-unlimited-changes).
The earlier proof uses a different obstruction on arms 9 and 13. Here even **an
arbitrary finite history at 1/7 with only one mobile helper** still admits
nearby inputs to its right. This matters even though the correct answer at 1/7
is already the distance AX.

### Preserve a whole history

Choose proof coordinates A = 0, B = 7 and X = 1 + h. At h = 0 the arms are 1
and 6. Fix a finite execution there with at most one creation. Treat each
successive version of the helper Y separately. Include all ties and strict signs
imposed at its placement or observed while it remains in that position. Original
comparisons involve the distinct lengths 1, 6 and 7. No two are equal or in a
ratio of two, so all these original signs persist.

For each version we show that we can choose the helper continuously for all
sufficiently small h ≥ 0, starting with its given distances. Strict signs and
vacancy then persist. A Change altered at least one distance to a survivor at
zero, and that difference remains nonzero. Intersect the finitely many right
neighborhoods. The same instructions, answers and final pair occur on all those
nearby inputs. The construction needs no information about h.

### Check the ties on one version

As in
[the determinant argument](../papers/six.md#3-finite-tests-for-two-ties-on-one-helper),
write y for the axial coordinate and v for the squared norm. Every gap row has
form a v + b y + c, of degrees 0, 1 and 2 in h. With no ties keep the chosen
point fixed. With ties, choose one row involving Y. It has nonzero normal in v
and y. There are two possibilities.

1. Every other tie has zero minor with that row at h = 0. Consistency makes the
   rows proportional there. The **steadyOne** calculation shows that all the
   proportionalities persist. The minors have degree at most three and vanish at
   four distinct samples. The helper can follow this single sphere or bisector
   continuously, keeping its direction from the moving center or translating
   with the bisector. The sphere has strictly positive radius.
2. Some pair has nonzero minor D at zero. It remains nonzero nearby. Solve for
   v = V/D and y = J/D by Cramer's rule. V has degree at most three and J at
   most two. Every other tie has zero three-row determinant at zero. For pairs
   possible at zero, **steadyPair** checks that every such determinant vanishes
   at four samples, hence identically. Thus all ties persist provided the
   solution remains realizable.

For the second case the squared perpendicular component is S/D², where S = VD −
J² has degree at most four. Positive S at zero suffices by continuity. At a
tangency S(0) = 0. The **tangency** calculation checks that S either vanishes at
all five samples or satisfies

    48 S(1) − 36 S(2) + 16 S(3) − 3 S(4) > 0.

For a quartic with zero constant term the left side is twelve times the linear
coefficient. Thus S is nonnegative just to the right of zero. Use its
nonnegative square root divided by |D| for the perpendicular length and keep a
fixed perpendicular direction. This is why the argument uses a **right**
neighborhood. For example, the two spheres AY = 2 AX and 2 XY = XB are tangent
at a seventh and are disjoint immediately to its left.

[Bound.lean](Bound.lean) checks all 27 possible imposed tie rows and all 36 read
rows in **one_seventh**. The coordinates with h = 1, 2, 3 and 4 are
interpolation samples only. No legality assumption at those positions is needed.
**tangency_to_right** checks the quartic argument.

### Why the report fails

Normalize AB back to one. For every positive ε there is a reduced fraction p/n
strictly between 1/7 and 1/7 + ε with 1/n < ε. Take p = k + 1 and n = 7k + 6 for
sufficiently large k. Any common divisor divides 7p − n = 1. This is
**nearby_sevenths** in Lean. The required measure tends to zero, but the same
reported pair has separation tending to its positive separation at a seventh.
That contradicts correctness on all commensurable inputs. Thus every correct
elementary solver must create at least twice at a seventh. The passage from the
checked row calculations to a complete finite execution is the continuity
argument above.

## What if we can only create one helper?

Under this limit the saved algorithms attain the following simultaneous maxima.
W is minimized first. The read minimum here is **at that W**. The F minimum
holds even with unlimited work.

|  N | Minimum W | Minimum R at that W | Minimum F |  C |
| -: | --------: | ------------------: | --------: | -: |
|  5 |         7 |                   4 |         2 |  1 |
|  6 |         8 |                   4 |         3 |  1 |

In particular, any seven-operation solution at 6 would need at least two
creations on some scored run. Whether such a solution exists remains open.

```sh
./build/gcd-search 5 --creations 1 --max-work 7 --minimize R --quiet
./build/gcd-search 6 --creations 1 --max-work 8 --quiet
./build/gcd-search 6 --creations 1 --max-work 8 --minimize R --quiet
./build/gcd-search 6 --creations 1 --max-work 8 --minimize F --quiet
```

### Why two imposed decisions fail at six

The three lengths at 1/6 are proportional to 1, 5 and 6. As in
[§2.1](../papers/six.md#21-why-the-two-positions-in-h-are-special), no ratio of
distinct lengths is a power of two. The same argument therefore requires a
placement with two ties. Under a two-decision limit these must be the first
imposed decisions. The original cuts put a sixth, a fifth, a quarter and the
unscored 1/100 on the same strict side of every cut. If the helper was created
freely, put it far away through the first observations. The same placement must
then be legal at all four inputs. With one helper there are no more changes
available under the limit.

Dependent ties leave the single-surface obstruction. For independent ties,
**outer_third** in [Bound.lean](Bound.lean) checks all pairs. It grants free
success at each rank drop, rejects pairs failing the necessary vacancy or
squared-norm conditions at any of the four positions, and checks the
determinants of all prospective reads. At least one scored position still cannot
be isolated. At five the two-decision lower bound already follows from 2/5.

### A smaller necessary test for all one-helper algorithms

[single.hpp](single.hpp) asks whether the algorithm could win a more permissive
game. Use the scored positions through min(N,6), plus 1/100 and 99/100. The
latter two are unscored examples of inputs at which a placement on a shared
history must be legal. The game may stop when no scored positions remain. It
never requires work on a branch containing only unscored positions.

Start in the original triple. Defer an unconstrained creation as in §1 of
[the analysis](../papers/six.md). At the first constraint pay for one creation.
For a placement, including a Change, give the algorithm one of the following
choices. Discard restrictions from old helper positions. Relax the
imposed-decision limit, retaining the cost of each decision counted toward work.

- With only strict constraints, pay one decision. In addition to the original
  cuts allow any binary partition of the current positions.
- With one independent tie, pay one decision. Test which strict signs of a read
  are possible at each position on the entire surface, including vacancy. If
  both are possible let the algorithm choose the more convenient sign separately
  at every position. When neither is possible, grant immediate success there,
  except for a comparison identical on the surface throughout the interval.
  Ignore that uninformative comparison.
- With two independent ties, pay two decisions. Check that the pair could be
  placed at all remaining samples. Give away every rank drop at the next
  informative read. Elsewhere the determinant and minor determine the signs.
  Grant success at a zero of a nonidentical determinant. Additional imposed
  decisions cannot change these values.

Each read still costs one. The two strict groups must both admit continuations
within the remaining work and read limits. Identical ties may be omitted. A rank
drop retained through such an omission is harmless. A subsequent placement still
has to be legal on it. If a read splits off nothing, or a placement keeps the
very same options, delete it. The game forgets earlier restrictions after every
action. There is no advantage to spending work to reach exactly the same state.

To see necessity, follow **one** persistent history for every position still in
play. Initially all neighboring rational inputs are possible. For a single
surface the strict answers chosen so far have only restricted it to a relatively
open piece. Any nonforced equality can be avoided there, retaining local
persistence. For two independent ties at a regular position the distances are
continuous and fixed by the pair. A legal Change cannot prevent this argument.
At a single surface it adds an open exclusion, and at a regular pair there is
only one distance pattern. Thus each surviving sample can be followed through a
strict answer the game allows. The game can also discard positions the real
algorithm still has to handle. A real algorithm must cover every such history.
Induction on remaining work therefore sends any real solution to a win in this
game. Losing the game rules out a solution. Winning it merely allows full search
to continue.

The C++ program memoizes the position subset, current surface or pair, remaining
work and remaining reads. It uses this test through eight units of work. The
table's exclusions for reads and for seven work at six come from this finite
computation. Lean checks the separate outer-third calculation. The memoized
computation itself is covered by executable regression tests, including an
optimistic win at four that the full search rejects.
