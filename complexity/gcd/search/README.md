# Searching for a minimum-work GCD solver

The input to the search is a cutoff N. The output is a prescription for the
Observer in [the GCD paper](../the_cost_of_finding_the_gcd.md). It must be
correct on every commensurable input. Only inputs with reduced arm lengths p and
q satisfying p + q ≤ N count toward its worst work. Minimize the maximum **sum
on a run** of reads, imposed decisions and creations.

A different prescription may win at each cutoff. The program does not find one
prescription simultaneously optimal at all sizes. The prepared investigator of
§10.21 can use these optimum values when writing its tree. Knowing an interval's
value alone would not give the investigator the solver that attains it.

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
```

The Lean check uses the existing GCD project and is independent of the C++
build. The second search can exit with status 2. Its output then gives the
remaining interval for the minimum and a working upper-bound prescription.

- Use **--jobs J** to choose the OpenMP worker count. By default the OpenMP
  runtime chooses. Start with a few workers if memory is limited.
- **--seconds S** sets a cooperative deadline for optimization and symbolic
  checks, including time already spent preparing the candidate. Construction and
  executing an example can outlast this deadline. **--max-work W** limits the
  budgets tried. Without limits the full search can run for a very long time.
- **--exhaustive** skips the short-work lower bound and the fast return of the
  constructed candidate. It still removes redundant instructions and uses the
  elementary cuts and gap obstruction in §§10.10–10.12.
- **--construct** only makes a candidate. Add **--verify** to run the symbolic
  checker on it. Full optimization always checks a winning tree before returning
  it. **--quiet** suppresses the tree.
- **--run P Q** executes one allowed run on two positive integer lengths, even
  outside the cutoff. The simulator uses their positions to answer the solver's
  questions. It retains all earlier constraints as it selects one consistent
  history. A numerical GCD checks a direct report. The solver cannot read those
  integers.
- Exit 0 means the requested mode succeeded. Only an **optimum** line reports a
  minimum. Exit 2 leaves the search unresolved. Exit 1 indicates an error,
  including a failed standalone check. Solver uncertainty and interrupts never
  count as a proof of infeasibility.

## Results from local runs

|  N | Lower bound | Verified upper bound | Instruction rounds in the returned tree |
| -: | ----------: | -------------------: | --------------------------------------: |
|  2 |           1 |                    1 |                                       1 |
|  3 |           2 |                    2 |                                       2 |
|  4 |           5 |                    5 |                                       3 |
|  5 |           5 |                    8 |                                       5 |
|  6 |           5 |                   12 |                                       7 |
|  7 |           5 |                   16 |                                       9 |
| 10 |           5 |                   28 |                                      15 |

The first two cases also finished with the short-work bound disabled. The
minimum at 4 uses the argument below. Full enumeration without that bound did
not finish in 90 seconds. A 15-second run with 24 workers at 5 did not settle
the minimum. The later rows are constructive results only.

For 4 the first two questions are independent. Ask X whether twice AX is less
than, equal to or greater than XB and vice versa. A tie identifies a third.
Between the thirds test the midpoint. Below the left third, create Y with twice
AY equal to AB. Ask whether twice AX equals AY. A tie means AX is one quarter of
AB and is the answer. Use the reflected procedure on the other side. Every other
feasible branch hands off to Euclid. Y can be off the line. The worst path has
three reads, one imposed decision and one creation. A single placement counts as
one instruction round with all of its actions charged. The program does not
prove minimum parallel depth.

## How the implementation works

[policy.hpp](policy.hpp) first builds an upper bound by dynamic programming. A
subproblem records the remaining reduced pairs, and which arm is known shorter
from observed answers. It tries batches of the three cuts, a reflection to
subtract the shorter arm when its side is known, and radius tests for quarters
and fifths. A tie on a cut can finish immediately. An empty group uses the
unrestricted handoff. Subtraction preserves coprimality and reduces the sum.
Retired endpoints stay outside the new interval. A radius helper can always
avoid finitely many other individuals. The program minimizes work then
instruction rounds within these choices. This part is intentionally much smaller
than the complete search.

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
