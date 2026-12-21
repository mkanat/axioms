# Checking Proof From Reason Alone in Lean

[Paper](../proof_from_reason_alone.md) · [Imports](ReasonProof.lean) ·
[Dependency and execution checks](ProofAudit.lean)

From the repository root, with Lean installed through Elan, run

```sh
cd proof/lean
lake exe cache get
lake build
lake test
```

The cache step downloads compiled mathlib files and can be omitted if they are
already available. Lake uses the
[space](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
and [mathematics](../../math/lean/README.md) projects in this checkout. To
repeat the audit even when Lake has cached its result, run
`lake env lean ProofAudit.lean` from this directory.

## Which claims can I check?

The names below are in the `ReasonProof` namespace. The paper links to the files
at the corresponding arguments.

### Finite books

[Proof.lean](Proof.lean) implements
[path replay](../proof_from_reason_alone.md#32-what-does-the-checker-pay). The
array contains one arrow per strict decision and both directions of each tie.
References start at zero. Examples cover strict and tied paths, a disconnected
step and an out-of-range reference. `answer` proves the answer for every
relation on finite descriptions that satisfies the array and the space paper's
[Rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean).
Consistency is a separate obligation. `midpoint_answer` proves the conclusion of
§5.2 for an arbitrary participant given by its list of shares.

[Reduction.lean](Reduction.lean) checks algebraic steps of §§8–9, including the
orthogonality tests and the repeated squaring induction. The full reductions,
the certificate algorithms and their cost bounds have written proofs. The two
original files also work on their own in the space project.

### Reuse, memory and checking a proof

- [§§11.1–2](../proof_from_reason_alone.md#111-check-the-instructions-once).
  [Reuse](ReasonProof/Reuse.lean) derives `reuse` from the
  [formation argument](../../math/lean/ReasonProblem/Logic/Structural.lean).
  [Line](ReasonProof/Line.lean) proves preservation, the exact condition for
  creating a fresh endpoint (`new_iff`) and its repeated availability (`fresh`).
  `realized` exhibits the first two extensions. Every intermediate point used in
  the argument is present in the system in which it is cited.
- [§11.3](../proof_from_reason_alone.md#113-what-must-a-proof-remember).
  [Records](ReasonProof/Records.lean) proves `proof_iff` for a specified goal
  and `future_iff` for every starting condition and every goal about the record.
  [Switch](ReasonProof/Switch.lean) shows how a single answer can be
  insufficient. [Timing](ReasonProof/Timing.lean) distinguishes possible future
  answers from possible **next** answers.
- [§11.4](../proof_from_reason_alone.md#114-can-we-find-the-invariant).
  [Selection](ReasonProof/Selection.lean) derives induction by deletion.
  [Search](ReasonProof/Search.lean) and [Tables](ReasonProof/Tables.lean) prove
  independence of deletion order and correctness of the finite tests.
  [Solver](ReasonProof/Solver.lean) implements `Table.solve`. Its theorem
  `decides` requires a complete list of candidates and an exact table of
  possible starts and steps. [Trials](ReasonProof/Trials.lean) proves those
  obligations for both versions of the alternating question and checks a case
  requiring two passes.
- [§11.5](../proof_from_reason_alone.md#115-where-does-the-table-come-from).
  [LocalCases](ReasonProof/LocalCases.lean) derives the exact table from finite
  decision records. `selection` needs only the cases. `transfer` shows what
  follows for any construction they cover. The reduction uses the space paper's
  matrix criterion. The matrix feasibility test is not implemented here.
  [Alternation](ReasonProof/Alternation.lean) verifies the reduction against
  both directly listed tables.
- [§12.3](../proof_from_reason_alone.md#123-what-result-does-a-finished-path-have).
  [Check](ReasonProof/Check.lean) proves existence, uniqueness and agreement
  with the evaluation equations. [ReplayCheck](ReasonProof/ReplayCheck.lean)
  applies them to the original program. `Path.answer` derives soundness again
  from the rules for a finished writing. `Path.examples` checks both acceptance
  and rejection. Only `Path.as_list` needs induction on lists to identify every
  Lean list as a finished writing.

### Infinite families of finite records

- [§13](../proof_from_reason_alone.md#13-can-every-finite-selection-leave-all-three-answers-open).
  [LimitBook](ReasonProof/LimitBook.lean) proves `consistent`, `forced` and
  `all_three`. [Depth](ReasonProof/Depth.lean) characterizes the replies
  possible for every selection. [Spelling](ReasonProof/Spelling.lean) checks the
  lower bound on nesting even after regrouping.
- [§14](../proof_from_reason_alone.md#14-which-proofs-use-only-finitely-many-entries).
  [Finitary](ReasonProof/Finitary.lean) proves `cut`, `sound_iff` and
  `finite_iff` for monotone rules, with finite use required for the last
  equivalence. `LimitBook.no_derivation` applies the result to the individual
  premises of §13. A universally quantified statement about those premises
  changes what is given.
- [§15](../proof_from_reason_alone.md#15-what-inference-suffices-for-an-infinite-family).
  [StabilityRule](ReasonProof/StabilityRule.lean) proves soundness and
  completeness. For soundness, `Rules.stable` supplies a finite chain of
  pairings. `RepeatedPair.count` supplies the branch index.
  [Answers](ReasonProof/Answers.lean) specializes to families of legal space
  records. [FiniteLeaves](ReasonProof/FiniteLeaves.lean) reduces each finite
  conflict to ordinary matrix tests. [Branches](ReasonProof/Branches.lean) gives
  the end-to-end statement `StabilityRule.criterion` for any enumeration
  covering the ordered questions. `orders_exist` supplies such an enumeration.
- [§16](../proof_from_reason_alone.md#16-how-much-of-the-book-does-one-branch-need).
  [TieExample](ReasonProof/TieExample.lean) uses **one** ordinary decision per
  entry. `LimitBook.verdict` combines the one-split proofs and the impossibility
  of a finite conflict at the root. `cites_left` and `cites_right` characterize
  the selections that close each positive branch.

## What does the audit check?

[ProofAudit.lean](ProofAudit.lean) walks the sources under `ReasonProof/`,
checks that the modules are imported and inspects the dependencies of their
declarations, including private ones. It rejects new axioms. It also checks
specific proof dependencies. For example `Path.answer` must use `Check.verify`
and the original program, and must be independent of the earlier soundness
theorem and `Path.as_list`.

The logical core consists of `Reuse`, `Records`, `Selection`, `Search`,
`Tables`, `Check` and `Finitary`. It uses quantification over predicates in the
proof. The audit allows elementary logic, equality and pairing, checks the
recursors it uses, and excludes dependencies on natural numbers, lists, sets,
real numbers and classical choice. The executable solver uses ordinary finite
recursion on numbers and lists. Neither it nor the core depends on a Lean axiom.

The applications may use Lean's propositional extensionality, quotient soundness
and classical choice. In particular completeness uses classical reasoning and
the mathematics project's
[joint satisfaction theorem](../../math/lean/ReasonProblem/Possibility/Records.lean).
Quantification over every branch is a claim in a proof. It gives the Observer no
infinite operation and supplies no general finite decision procedure for
arbitrary families.

The audit also compares the solver with direct enumeration of all four candidate
selections on all 10,000 two-column tables having at most one next row per row.
The general proof in `Solver.lean` allows multiple next rows.

For a separate kernel replay after building and testing, run the loop below from
`proof/lean`. It checks one module at a time. The root
[`ReasonProof.lean`](ReasonProof.lean) contains only imports and documentation.
Passing its name to `leanchecker` selects all the submodules together, which can
crash this version of the checker.

```sh
lake env bash -c '
  set -eu
  export LEAN_NUM_THREADS=1
  for file in Proof.lean Reduction.lean ReasonProof/*.lean ProofAudit.lean; do
    module=$(printf "%s" "${file%.lean}" | tr / .)
    leanchecker -v "$module"
  done
'
```
