# Computation on a Line — Mathematical formalization

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

This is the mathematical companion to
[Computation on a Line](computation_on_a_line.md). We use the
[space formalization](../space/formalized.md) at its current finite stage,
including the distinction between construction and proof in §5. All references
to theorems in the [Lean development](lean/README.md) are in the namespace
`ReasonComputation` unless otherwise specified.

## Part I. Model

### 1. The Observer's resources

A **board** is a finite stage of individual Entities with a complete system of
answers as in the space paper. It comes with a certificate that an injective
drawing on the real line represents those answers. Only boards obtained by
finite histories from the specified initial pair are needed. An extension
preserves every old answer, including answers about Collections.

An individual can be designated, compared for identity and referenced again. The
Observer can enumerate the finite stock, ask ordinary Similarity questions and
use the following pair of ties on distinct individuals.

$$
 M(X,Y,Z) \quad\Longleftrightarrow\quad
 X\sim_Y Z\quad\text{and}\quad Y\sim_X (X,Z).
$$

By §§33–35 of the space formalization, these decisions are equivalent to
$2y=x+z$ in the drawing. Lowercase letters denote positions in a proof. The
second test is the only form of Collection comparison required.

For distinct X and Z, search the current individuals other than X and Z for a Y
satisfying both ties. If none succeeds, introduce a fresh Y and impose the two
ties. To extend X through Y, search for Z instead. Both searches terminate after
at most $2N$ Similarity questions on the old stock of $N$ individuals.
Existence, uniqueness, and the preservation of old decisions follow from the
same sections.
[FiniteSearch](../space/lean/ReasonSpace/ReasonSpace/FiniteSearch.lean) verifies
the finite branching procedures. All searches below can scan the same finite
stock again. No persistent list of the results of a scan is needed.

**Control convention.** The Observer follows a fixed finite table, retains a
location in it and can designate a fixed number of individuals. A reference can
be redirected to another existing individual. Two references may agree. The
table can use a finite local store, equivalently a further subdivision of the
control locations. In addition to the four persistent stack references, we use
the fixed landmarks and a bounded number of temporary references for each
search. The finite enumeration of present individuals is the one used in the
space paper. The table has no access to coordinates, a numerical index of a
label, a history of its answers or an arbitrary real parameter.

These are conventions for executing instructions. The axioms of Similarity do
not select an instruction or compel the Observer to act.

### 2. Finite constructions and partial computations

Each invocation of a table row consists of a finite tree of operations and
tests. A leaf either stops or designates the next row. Call one invocation a
**step**. There is no recursive call to another row inside a step.

A **completed computation** is a finite path from an initialized state to a
stop. A step bound supplied to the proof counts completed rows. The Observer
receives no clock or step count. A request for any prescribed finite prefix,
with early stopping allowed, is a finite construction. An unrestricted run
denotes a partial function by its completed computations. In particular no
answer is obtained by taking a limit of a sequence of unfinished computations.

### 3. Landmarks and statements

Start with two distinct labels A and B. Choose coordinates $0,1$ for their
drawing. Extend A through B to C and B through C to D. Bisect A and B at E. The
five labels now have positions $0,1,2,3,1/2$ respectively. The scale and
orientation are proof conventions fixed by the ordered pair A, B.

**Theorem 1 (stack).** A reference to one existing individual, together with the
retained board, suffices to store a finite word over four letters. Push takes at
most two new individuals. Reading the first letter of a nonempty word takes two
ordinary Similarity questions. Pop needs no new individuals. A word of length
$d$ requires at least $d+1$ distinct individuals in this representation.

**Theorem 2 (simulation).** Start with a matching pair of states as in §7. Every
finite path from the source state can be realized by a finite history on the
line. Conversely every permitted path from the line state follows the source
machine, with the same control, local store and four stack contents. Every
reachable live state has a successor.

**Theorem 3 (universality).** There is a single finite control table such that
for every partial recursive $f:\mathbb N\rightharpoonup\mathbb N$ there exists
an index $p$ with the following property. For every $n$, the input $[p,n]$ has a
finite initialization from A and B. From every such initialization the set of
final register and control states is exactly

$$
 \{\operatorname{out}(m)\mid f(n)\text{ is defined and equals }m\}.
$$

Distinct $m$ give distinct outputs. The same table can execute arbitrarily long
finite prefixes on an undefined input.

Here $p$ and $n$ are supplied as a finite word. Only that word varies. The four
stack names, the alphabet, the local store and the finite set of instructions
stay fixed even when the function changes.

The equality of output sets concerns the four references and finite control. Two
boards at a stop may contain different unused individuals. In fact, if the
source stops after $k$ steps, every execution continued until it stops does so
after $k$ steps. The source transition is deterministic, and the matching
relation of Theorem 2 preserves the stop test at each step. The number of
Similarity questions within a step can vary with the board.

## Part II. Memory

### 4. A reversible placement

Use the letters A through D as names for their corresponding anchors. Put
$W(\epsilon)=1/2$ for the empty word. The leftmost letter is the top. For a
letter with anchor coordinate $a$ and an existing word with coordinate $x=W(w)$,
make the two decisions

$$
 M(a,U,x),\qquad M(A,Y,U).
$$

Here the arguments of $M$ denote the individuals at those positions. In the
drawing these decisions give

$$
 u=(a+x)/2,\qquad W(aw)=y=u/2=(a+x)/4.
$$

Inductively $0<x<1$. Thus $x$ differs from every anchor, $u>0$, and both
midpoint tests are permissible on their respective triples. The output is
strictly inside $(a/4,(a+1)/4)$, hence again in $(0,1)$. A midpoint already
occupied by an individual is reused. In particular the formulas cannot introduce
a second individual at an old mark.

The **storage invariant** for the empty word requires E. For $aw$ it requires
the individuals at $W(aw)$ and $(a+W(w))/2$, and the storage invariant for $w$.
Histories preserve the invariant because they retain every old point. The two
placements therefore establish the invariant for each push. Starting at E and
pushing from right to left initializes any finite word. The list $w$ indexes the
proof. It is absent from the machine's instructions.

### 5. Reading and restoring

The empty word is recognized by identity with E. A nonempty word never lands at
E or either of the other quarter boundaries. To compare a current point $x$ with
distinct alternatives $l<r$, the weak preference for the left alternative is
equivalent to $2x\leq l+r$. This follows by subtracting the two squared
distances. Use the following table.

| First comparison at $x$ | Second pair | Left wins | Right wins |
| ----------------------- | ----------- | --------- | ---------- |
| A preferred to B        | A, E        | A         | B          |
| B preferred to A        | E, B        | C         | D          |

The interval calculation of §4 proves correctness and excludes ties and
coinciding roles. No point at either quarter division is needed.

Having read $a$, find U satisfying $M(A,Y,U)$ and then X satisfying $M(a,U,X)$.
The storage invariant supplies both witnesses. The equations force $u=2y$ and
$x=2u-a$. The resulting reference is exactly the previous one. The empty pop
leaves E unchanged and reports absence. Each nonempty pop takes at most $4N$
questions for the two scans in addition to the read.

In Lean, `Link` records the two tests and `Pop` uses the same relation in
reverse. `Push` allows any finite space history with a valid link at its end.
This permits extra placements. The two prescribed bisections give a particular
implementation with at most two new individuals. The subsequent simulation is
correct even in the presence of the extra placements.

### 6. Identity and capacity

If two word positions coincide, the empty test and the quarter tests agree. In
the nonempty case the top letters therefore agree. Cancel their common anchor in
§4 to get equality of the two tail positions. Induction gives equality of the
words. Conversely $W$ is a function, so the use of a shared suffix by different
registers is consistent.

The $d+1$ suffixes of a word of length $d$ have distinct lengths, so their
positions are distinct. All are occupied by the storage invariant. This proves
Theorem 1. The bound concerns this representation even if some intermediate
points also serve as stack positions.

## Part III. Control and computation

### 7. The source machine

We use mathlib's
[TM2 statements](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/StackTuringMachine.lean)
specialized to
[PartrecToTM2](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/ToPartrec.lean).
The four stack names are `main`, `rev`, `aux`, `stack`. The local store has five
values, one per letter and an absence value. A source configuration consists of
a control location or stop, the local store and four finite lists. A line state
has the same control and local store, with four references in place of the
lists. A world also contains the current board.

For source configuration $q$ and world $u$, the matching relation requires

1. the control location belongs to the finite support or is stopped,
2. the landmarks and storage invariants for all four lists hold on the board,
3. the line state equals the state obtained by replacing each list $w$ by a
   reference to the individual at $W(w)$.

The Lean representation of a reference uses the position as a unique name in the
certificate. `Mid` and `Near` require actual labels witnessing the decision. The
equality test at E is label identity by injectivity. The transition rule uses no
numerical operations on the names. In particular, the real numbers occurring in
`State` do not give the controller operations on real numbers.

### 8. The simulation proof

For a fixed source program $c$, let $S$ be `codeSupp c Cont'.halt`. It is a
finite set. Mathlib's `tr_supports` shows that the initial instruction is in $S$
and all jumps stay inside $S$. This matters because the type of all possible
instruction labels is infinite. Only the rows $\operatorname{tr}(l)$ with
$l\in S$ are used. Functions inside those rows take arguments from the finite
local store and the finite alphabet with absence, so they can be tabulated in
advance.

Translate each statement by structural recursion.

| Source instruction | Operation on the line                                                     |
| ------------------ | ------------------------------------------------------------------------- |
| Push               | Choose the letter from the local store, perform §4, update one reference. |
| Peek               | Use §5 and update the local store.                                        |
| Pop                | Use §5, retain the tail reference and update the local store.             |
| Load               | Apply a fixed function to the local store.                                |
| Branch             | Use the local store to select one of two substatements.                   |
| Jump               | Return the next control location.                                         |
| Halt               | Return the stopped state.                                                 |

For each finite statement and every matching input, execution exists and every
execution preserves the match with the source result. Induct on the statement.
Jump and halt change only control. Load and branch reduce to the selected
subtree. The three stack cases use Theorem 1. Push extends the board while
retaining all four old stacks, including any shared points. The induction
hypothesis applies to the rest of the statement on that extended board. No stack
case repeats the enclosing statement.

For a live location, closure of $S$ now gives a matching successor in both
directions. The stopped location has no instruction. Induction on finite paths
gives Theorem 2. In particular the simulation cannot produce an early stop by
running out of points or choosing a different witness.

### 9. Fixing a single controller

The previous sections would still allow a different table for every function. We
now fix the table **before** choosing the program to run.

Use the denumeration of
[partial recursive codes](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/PartrecCode.lean)
in mathlib. Define $U(p,n)$ to be evaluation of code number $p$ on $n$. The
theorem `Nat.Partrec.Code.eval_part` and computability of decoding make $U$
partial recursive in two arguments. By the
[two-argument basis theorem](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/PartrecBasis.lean#L158)
and
[ToPartrec.Code.exists_code](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/Config.lean)
there is one stack-language source program $c$ whose value on $[p,n]$ is $[m]$
exactly when $U(p,n)=m$, with undefinedness preserved. Fix this $c$ and its
finite support from §8.

The input word is mathlib's `trList [p,n]` on the main stack. The other stacks
are empty. The alphabet A, B, C, D corresponds in order to the list separator,
number separator, zero digit and one digit in that implementation. Numerals use
least significant digit first, with an empty digit string for zero and B after
each number. For example, the list $[0,2]$ gives the word BCDB. Binary notation
here belongs to the chosen source program. The memory construction takes any of
the four letters in one push.

Mathlib's `PartrecToTM2.tr_eval` identifies the final source configuration with
the encoded value of $c$, including the possibility that there is no final
configuration. Theorem 2 transfers that equivalence in both directions. For
every partial recursive $f$, the theorem `Nat.Partrec.Code.exists_code` supplies
a description whose index $p$ satisfies $U(p,n)=f(n)$ as partial values for all
$n$. Loading is finite by §4. At a successful stop the local store is empty, all
auxiliary stacks are empty, and the main stack holds `trList [m]`. Reading its
digits back gives $m$ by induction on the binary numeral. Together with §6 this
proves output injectivity.

On undefined input there can be no reachable stop. Since every reachable live
location has a successor, induction gives a path of every prescribed finite
length. This proves Theorem 3 without adding an operation that completes an
infinite computation.

## Part IV. Scope and verification

### 10. Scope

The fixed table is supplied by an existence proof. We do not enumerate its rows
or claim that four stacks are necessary. The Observer's ability to apply a
finite rule and retain a fixed number of designations is explicit. The
construction supplies the variable memory and the geometric tests of its
contents. It gives no dynamics for a collection of unattended points.

The controller can also be simulated by an ordinary computer. Start with
coordinates 0 and 1. Bisection and reflection preserve dyadic rationals. Store
each created coordinate as an integer and a power of two, compare by clearing
denominators, and search the finite list of created positions. The prescribed
placements, tests and table lookups all terminate. This argument concerns the
specified algorithm. It gives no computational meaning to an oracle for
arbitrary completions of the space axioms.

The idea of one machine reading another machine's description goes back to
[Turing, §6](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf). For
related encodings of symbolic computation in geometry see
[Moore's generalized shifts](https://sites.santafe.edu/~moore/nonlinearity-gs.pdf)
and
[Orponen and Matamala's account of interval encodings of stacks](https://jyx.jyu.fi/bitstreams/06719a26-3f03-4ac3-a63a-633c274e0797/download).
Here the additional obligation is to realize the point operations by permissible
decisions, preserving every previous answer on existing labels.

### 11. Lean proof index

The [build and audit instructions](lean/README.md) describe how to check the
proofs. The table below distinguishes the implemented relations and theorems
from the explanatory resource counts and the converse algorithm of §10.

| Result | Lean declarations                                                                                                                                                                                                                                                        |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| §§1–3  | [Midpoint](lean/ReasonComputation/Line.lean#L58), [Similarity](lean/ReasonComputation/Line.lean#L85), [setup](lean/ReasonComputation/Line.lean#L115)                                                                                                                     |
| §4     | [Quarter bounds](lean/ReasonComputation/Line.lean#L31), [storage](lean/ReasonComputation/Stack.lean#L10), [push](lean/ReasonComputation/Stack.lean#L55), [loading](lean/ReasonComputation/Stack.lean#L117)                                                               |
| §§5–6  | [Read](lean/ReasonComputation/Stack.lean#L79), [pop](lean/ReasonComputation/Stack.lean#L102), [injectivity](lean/ReasonComputation/Line.lean#L36), [depth bound](lean/ReasonComputation/Universal.lean#L94)                                                              |
| §§7–8  | [Statements](lean/ReasonComputation/Controller.lean#L25), [simulation](lean/ReasonComputation/Controller.lean#L51), [forward](lean/ReasonComputation/Runs.lean#L52), [backward](lean/ReasonComputation/Runs.lean#L61), [execution](lean/ReasonComputation/Runs.lean#L98) |
| §9     | [Fixed table](lean/ReasonComputation/Universal.lean#L45), [output identity](lean/ReasonComputation/Universal.lean#L37), [universality](lean/ReasonComputation/Universal.lean#L80), [finite prefixes](lean/ReasonComputation/Universal.lean#L122)                         |
