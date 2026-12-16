# ReasonSpace

Lean 4.36 and mathlib proofs for
[Space From Reason Alone](../../space_from_reason_alone.md). The
[mathematical formalization](../../formalized.md) contains the definitions,
axioms, proofs and an index of the Lean results.

## Check the proofs

Run from this directory. On a new checkout, `lake exe cache get` fetches the
precompiled mathlib dependencies.

```sh
lake build
lake test
```

[Audit.lean](Audit.lean) checks the statements of representation, the converse,
the finite record criterion and continuation. It inspects the transitive axiom
dependencies of the public mathematical declarations under `ReasonSpace`. Only
`propext`, `Classical.choice` and `Quot.sound` are allowed.

The audit also resolves the Lean links in
[the formalization](../../formalized.md) and follows the constants in their
statements and proofs. Every Lean file in `ReasonSpace/` must contribute to at
least one linked declaration. Run `lake env lean Audit.lean` to repeat this
check after changing only the Markdown or adding a file outside the import
graph, since Lake can reuse a cached test.

For a separate Lean kernel replay, check the proof modules sequentially. The
aggregate parallel invocation has crashed on this machine.

```sh
for file in ReasonSpace/*.lean; do
  lake env leanchecker -v "ReasonSpace.$(basename "$file" .lean)" || exit 1
done
```

## What the theorem assumes

Start with [Laws](ReasonSpace/Questions.lean#L99) in the namespace
`ReasonSpace.Paper`. The type of individual labels has a finite enumeration. A
participant has a finite description using those labels.
[Regrouping](ReasonSpace/Regrouping.lean#L10) identifies descriptions using only
swaps, exchanges and repeated references.
[The equivalence proof](ReasonSpace/Regrouping.lean#L61) shows that two
descriptions are related exactly when their lists of shares agree.
[Legal descriptions](ReasonSpace/Regrouping.lean#L79) use distinct members at
every branch. The representation uses real entries for convenient arithmetic on
counts. [Validity](ReasonSpace/Shares.lean#L45) requires a common power-of-two
denominator, nonnegativity and total mass one.
[Formation](ReasonSpace/Recipes.lean#L16) proves that this is equivalent to a
finite expression built by joining distinct participants.

[Ask](ReasonSpace/Questions.lean#L9) requires three different participants with
three different representatives. The predicate `r t x y` records weak preference
for `x` at `t`. Reversing the alternatives gives the other bit. Both bits are
false on a forbidden question. [SameAnswers](ReasonSpace/Questions.lean#L94)
tests substitution in all three roles on the common domain. The two Balance
clauses are `balance` and `closer`. The positive integer witness in `stable`
selects a finite Collection.

[Representation](ReasonSpace/Theorem.lean#L26) accepts just these laws on the
current labels. It produces a finite-dimensional real inner product space of
dimension at most the number of labels minus one, truncated at zero, and a
[representation of all the answers](ReasonSpace/Drawing.lean#L28).
[The converse](ReasonSpace/Drawing.lean#L107) constructs the laws for every
injective drawing. Neither theorem requires a universe of additional points.

## How the forward proof works

1. [Small changes](ReasonSpace/Shifts.lean#L76) in full lists remain available.
   The [ray argument](ReasonSpace/Direction.lean#L117) handles missing
   questions. [Separate scaling](ReasonSpace/LocalSign.lean#L30),
   [changes of subject](ReasonSpace/Move.lean#L45) and
   [addition of signs](ReasonSpace/Addition.lean#L54) give a local comparison of
   changes.
2. [Null changes](ReasonSpace/Ranking.lean#L76) are removed in the
   [derived order](ReasonSpace/LocalOrder.lean#L79).
   [Stability](ReasonSpace/LocalMeasure.lean#L44) yields the bounds for
   [numerical measurement](ReasonSpace/Measure.lean#L103).
   [CommonOrder](ReasonSpace/CommonOrder.lean#L85) proves that the choice of
   full list does not affect the result. Lean takes cuts at ratios of natural
   numbers. The dyadic cuts in the text give the same supremum by density.
3. [Extension](ReasonSpace/Extension.lean#L9) and
   [reflection](ReasonSpace/Reflection.lean#L70) imply the
   [parallelogram identity](ReasonSpace/Plane.lean#L95).
   [The quotient](ReasonSpace/Inner.lean#L10) uses mathlib's
   `InnerProductSpace.ofNorm` after proving its hypothesis.
4. [Coordinates](ReasonSpace/Coordinates.lean#L59) realize the derived order.
   [Boundary](ReasonSpace/Boundary.lean#L87) and
   [Recovery](ReasonSpace/Recovery.lean#L73) show that this recovers the
   original answer even when some lists omit labels. The text proves this step
   with the measure before passing to the quotient. Lean uses its value on the
   quotient.

## Records and constructions

[Certificate](ReasonSpace/Certificates.lean#L55) reduces the existence of a
completion to feasibility of one positive semidefinite matrix indexed by the
given labels. Both weak bits of every entry must match. This is a mathematical
equivalence. There is no executable feasibility solver in this library.

[Creation](ReasonSpace/Creation.lean#L56) extends the entire old language.
[History](ReasonSpace/Recipes.lean#L48) checks each use of a midpoint or an
extension on the labels available at that step.
[Grid history](ReasonSpace/Recipes.lean#L114) realizes any requested positive
tolerance by finitely many such steps. [Thirds](ReasonSpace/Ladder.lean#L40) use
the new label inside a Collection.

The theorem about a complete system quantifies over arbitrary finite
expressions. The proofs use classical mathematics, including limits. The
Observer has no operation for taking a limit or listing all possible questions.
The historical survey, interpretations and individual figure captions are
outside the Lean theorem statements.
