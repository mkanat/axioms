# ReasonSpace

Lean 4.36 and mathlib proofs for
[Space From Reason Alone](../../space_from_reason_alone.md). The
[mathematical formalization](../../formalized.md) contains the definitions,
axioms, proofs and an index of the Lean results.

## Where to start

Import `ReasonSpace` for the whole paper. The folders follow the dependencies of
the proof. Each may import from the same folder or an earlier one, as well as
Lean's prelude and mathlib. The audit checks these boundaries.

1. **Foundations** defines finite expressions, formation, regrouping, shares,
   permissible questions, the comparison laws and record entries. Start with
   `ReasonSpace.Foundations.Questions` to see the assumptions.
2. **Representation** proves the forward theorem and its converse. `Comparison`
   derives the local ranking, `Measurement` gives it numerical values and
   `InnerProduct` constructs the space. Import
   `ReasonSpace.Representation.Theorem` for the representation result alone.
3. **Consequences** contains `Decisions` for comparisons, uniqueness and finite
   records, `Geometry` for lines, axes and figures, and `Constructions` for
   creation, grids and finite searches.
4. **Independence** gives a three-label counterexample for each field of `Laws`.
   The [independence theorem](ReasonSpace/Independence/Theorem.lean#L11) keeps
   formation, identity and permissible questions fixed. Only the counterexample
   to the domain convention
   [still agrees](ReasonSpace/Independence/Theorem.lean#L48) with a drawing on
   all permissible questions.

These are module paths. The paper's declarations remain in `ReasonSpace.Paper`,
with supporting results in `ReasonSpace`.

## Check the proofs

Run from this directory. On a new checkout, `lake exe cache get` fetches the
precompiled mathlib dependencies.

```sh
lake build
lake test
```

[Assumptions.lean](Audit/Assumptions.lean) checks the constructors and types for
finite descriptions, formation, regrouping, valid lists, Participation and the
comparison laws against §§3, 8 and 9. It also checks the definitions of equal
contribution, distinguishability and the finite mixtures in Stability. These
checks catch changes to the premises inside `Laws` even when the representation
theorem's signature is unchanged.

[Conclusions.lean](Audit/Conclusions.lean) checks how a drawing represents
answers, how a record is satisfied, what a matrix certifies, and how creation
preserves previous answers. It checks each of the eight independence clauses
separately, so moving a premise from one clause to another fails the audit.

[Audit.lean](Audit.lean) checks the statements of representation, the converse,
the finite record criterion, continuation, thirds, the square and the
dimensional ladder, as well as independence. It inspects the transitive axiom
dependencies of every declaration defined in the proof modules, including
private helpers. Only `propext`, `Classical.choice` and `Quot.sound` are
allowed. Compiler-generated `unsafe` implementations, such as `ctorIdx._impl`,
have no logical content and are skipped.

The audit resolves each declaration in [proof-index.tsv](proof-index.tsv) in
Lean's elaborated environment and follows dependencies in statements and proofs.
Every Lean file in `ReasonSpace/` must contribute to at least one indexed
declaration. The audit runs without the paper. Run `lake env lean Audit.lean`
after changing only the index or adding a file outside the import graph, since
Lake can reuse a cached test.

For a separate Lean kernel replay, check the proof modules sequentially. The
aggregate parallel invocation has crashed on this machine.

```sh
find ReasonSpace -name '*.lean' | sort | while read -r file; do
  lake env leanchecker -v "$(printf '%s' "${file%.lean}" | tr / .)" || exit 1
done
```

## Updating the proof index

The pre-commit hook in `axioms` checks and refreshes links in
`space/formalized.md` when the proof files, index, link tool or paper change. It
scans top-level Lean names and namespace scopes. It rejects missing, duplicate
or unregistered proof links. For a new entry, add a unique caption and fully
qualified declaration name separated by a tab to `proof-index.tsv`, and put
`[caption](lean)` in the paper. For a moved declaration with the same name, just
refresh the links.

From the `axioms` repository root, refresh before rebuilding the paper. Add
`--check` to the first command for a read-only check.

```sh
python3 tools/space_proof_index.py
python3 tools/latex/build.py space/formalized.md
```

## What the theorem assumes

Start with [Laws](ReasonSpace/Foundations/Questions.lean#L127) in the namespace
`ReasonSpace.Paper`. The type of individual labels has a finite enumeration. A
participant has a finite description using those labels.
[Regrouping](ReasonSpace/Foundations/Regrouping.lean#L12) identifies
descriptions using only swaps, exchanges and repeated references.
[The equivalence proof](ReasonSpace/Foundations/Regrouping.lean#L73) shows that
two descriptions are related exactly when their lists of shares agree.
[Legal descriptions](ReasonSpace/Foundations/Regrouping.lean#L92) use distinct
members at every branch. The representation uses real entries for convenient
arithmetic on counts. [Validity](ReasonSpace/Foundations/Shares.lean#L78)
requires a common power-of-two denominator, nonnegativity and total mass one.
[Formation](ReasonSpace/Foundations/Formation.lean#L15) proves that this is
equivalent to a finite expression built by joining distinct participants.

[Ask](ReasonSpace/Foundations/Questions.lean#L11) requires three different
participants with three different representatives. The predicate `r t x y`
records weak preference for `x` at `t`. Reversing the alternatives gives the
other bit. Both bits are false on a forbidden question.
[SameAnswers](ReasonSpace/Foundations/Questions.lean#L119) compares the answers
of two subjects to every pair of alternatives they can both compare. The fields
`balance` and `closer` express Balance and Affinity, respectively. The positive
integer witness in `stable` selects a finite Collection.

[Representation](ReasonSpace/Representation/Theorem.lean#L28) accepts just these
laws on the current labels. It produces a finite-dimensional real inner product
space of dimension at most the number of labels minus one, truncated at zero,
and a
[representation of all the answers](ReasonSpace/Representation/Drawing.lean#L47).
[The converse](ReasonSpace/Representation/Drawing.lean#L102) constructs the laws
for every injective drawing. Neither theorem requires a universe of additional
points.

## How the forward proof works

1. [Small changes](ReasonSpace/Representation/Comparison/Shifts.lean#L94) in
   full lists remain available. The
   [ray argument](ReasonSpace/Representation/Comparison/Direction.lean#L129)
   handles missing questions.
   [Separate scaling](ReasonSpace/Representation/Comparison/LocalSign.lean#L35),
   [changes of subject](ReasonSpace/Representation/Comparison/Move.lean#L49) and
   [addition of signs](ReasonSpace/Representation/Comparison/Addition.lean#L60)
   give a local comparison of changes.
2. [Null changes](ReasonSpace/Representation/Comparison/Ranking.lean#L104) are
   removed in the
   [derived order](ReasonSpace/Representation/Measurement/LocalOrder.lean#L71).
   [Stability](ReasonSpace/Representation/Measurement/LocalMeasure.lean#L49)
   yields the bounds for
   [numerical measurement](ReasonSpace/Representation/Measurement/Measure.lean#L111).
   [CommonOrder](ReasonSpace/Representation/Measurement/CommonOrder.lean#L93)
   proves that the choice of full list does not affect the result. Lean takes
   cuts at ratios of natural numbers. The dyadic cuts in the text give the same
   supremum by density.
3. [Extension](ReasonSpace/Representation/InnerProduct/Extension.lean#L24) and
   [reflection](ReasonSpace/Representation/InnerProduct/Reflection.lean#L78)
   imply the
   [parallelogram identity](ReasonSpace/Representation/InnerProduct/Plane.lean#L102).
   [The quotient](ReasonSpace/Representation/InnerProduct/Inner.lean#L11) uses
   mathlib's `InnerProductSpace.ofNorm` after proving its hypothesis.
4. [Coordinates](ReasonSpace/Representation/Coordinates.lean#L72) realize the
   derived order. [Boundary](ReasonSpace/Representation/Boundary.lean#L102) and
   [Recovery](ReasonSpace/Representation/Recovery.lean#L82) show that this
   recovers the original answer even when some lists omit labels. The text
   proves this step with the measure before passing to the quotient. Lean uses
   its value on the quotient.

## From answers to geometry

The [proof index](../../formalized.md#lean-proof-index) follows T1–T9. Start
with the entries there for the statements of the results. A lemma named
`RepresentsAll.*` works inside a particular drawing. When a result needs lengths
or dimensions, [`Laws.model`](ReasonSpace/Consequences/Decisions/Model.lean#L33)
chooses a drawing supplied by T1. The
[shape theorem](ReasonSpace/Consequences/Decisions/Model.lean#L76) compares it
with every other drawing of the same answers.

For example, [`Cross`](ReasonSpace/Consequences/Geometry/Cross.lean#L20) records
the midpoint decisions for B and two ties for D.
[`Cross.coordinates`](ReasonSpace/Consequences/Geometry/Cross.lean#L37) derives
perpendicular unit arms after choosing BC as the unit.
[`Cross.square`](ReasonSpace/Consequences/Geometry/Cross.lean#L64) compares the
two prescriptions for R entirely in the language of decisions. The
[frame](ReasonSpace/Consequences/Constructions/Frames.lean#L26) generalizes
these decisions to an arbitrary finite family of rulers.

## Checking a rational drawing

[Certificate](ReasonSpace/Consequences/Decisions/Certificates.lean#L70) reduces
the existence of a completion to feasibility of one positive semidefinite matrix
indexed by the given labels. Both weak bits of every entry must match. This is a
mathematical equivalence.

[RationalWitness.check](ReasonSpace/Consequences/Decisions/RationalWitness.lean)
checks a supplied rational drawing with exact arithmetic. Give it a coordinate
table and a list of decisions on finite descriptions. Use `.lt` when the first
alternative is closer, `.gt` when the second is closer and `.eq` for a tie.
Acceptance proves consistency. Rejection applies only to the supplied drawing.

Run this example in the project to check a two-fifths construction. The first
drawing passes and the second fails.

```sh
lake env lean --stdin <<'LEAN'
import ReasonSpace
open ReasonSpace.Paper ReasonSpace.Paper.RationalWitness

def twoFifths : Fraction := ⟨2, 5, by decide, by decide, by decide⟩
def line (t : ℚ) : Fin 3 → Fin 1 → ℚ := ![![0], ![t], ![1]]
def request : Decision (Fin 3) :=
  let q := twoFifths.question 0 1 2
  ⟨q.1, q.2, .joint q.1 q.2, .eq⟩

#eval check (line (2/5)) [request]
#eval check (line (1/3)) [request]
LEAN
```

[Audit examples](Audit/Examples.lean) also exercise signed fractions, a square,
strict preferences, coincident labels, forbidden questions and both outcomes of
the fraction search.

## Constructions

[Creation](ReasonSpace/Consequences/Constructions/Creation.lean#L91) extends the
entire old language.
[History](ReasonSpace/Consequences/Constructions/Recipes.lean#L33) checks each
use of a midpoint or an extension on the labels available at that step.
[Grid history](ReasonSpace/Consequences/Constructions/Frames.lean#L137) realizes
any requested positive tolerance by finitely many such steps.
[Thirds](ReasonSpace/Consequences/Constructions/Steps.lean#L144) use the new
label inside a Collection. The
[search for a third](ReasonSpace/Consequences/Constructions/Thirds.lean) reuses
the unique matching label or proves that a fresh one can be added. With `k`
labels the scan skips both endpoints, leaving `k - 2` candidates. Each needs at
most two questions. Creation takes two further decisions.

[Ordinary ruler operations](ReasonSpace/Consequences/Constructions/Dyadic.lean)
reach exactly the signed dyadic positions starting from zero and one.
[Fraction.search](ReasonSpace/Consequences/Constructions/Fractions.lean) uses
nested Collections to test any other rational position, including positions
outside the unit interval. It asks one question per candidate and skips both
endpoints. If the search fails on a full list, one fresh label with the tie
suffices.

[Programs](ReasonSpace/Consequences/Constructions/Programs.lean) compiles finite
descriptions, signed dyadic ruler positions, the square corner and grids into
bisection and extension steps. The square takes two steps. The binary ruler
recipe for `m / 2^n` takes at most `2 * Nat.log 2 m.natAbs + 1 + n` steps. Each
step scans a duplicate-free enumeration of the current labels, reusing a label
or requesting the two decisions for a fresh one. For a recipe of `n` operations
starting with `k` labels, `Certified` gives the result on every consistent
branch and exactly `n` steps on every branch. From these, `Certified.within`
bounds the number of questions by `2 * n * (k - 2) + n * (n + 1)`, with natural
number subtraction, and `Certified.history` gives a history preserving the old
answers. The choice of a finite approximation to arbitrary real input is an
existence proof. The recipe builder takes integer instructions and a list of
axes.

The theorem about a complete system quantifies over arbitrary finite
expressions. The proofs use classical mathematics, including limits. The
Observer has no operation for taking a limit or listing all possible questions.
The historical survey, interpretations and individual figure captions are
outside the Lean theorem statements.
