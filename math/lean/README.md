# Lean checks for the mathematics papers

[Papers](../README.md) · [Project](ReasonProblem.lean) ·
[Audit](ProblemAudit.lean)

The main project uses Mathlib and the
[space formalization](../../space/lean/ReasonSpace/README.md). The separate
[Line](ReasonProblem/Line.lean) corollary imports
[ReasonComputation](../../computation/lean/README.md) when running the audit.
The other modules do not import that computer. No result assumes an operation of
Change.

## Running the checks

Use the pinned Lean toolchain in this directory.

```sh
lake exe cache get
lake build
lake test
for file in ReasonProblem/*.lean; do
  lake env leanchecker -v "ReasonProblem.$(basename "$file" .lean)" || exit 1
done
```

The audit requires a nonempty set of declarations under `ReasonProblem`. It
rejects new axioms and checks transitive dependencies against propositional
extensionality, classical choice and quotient soundness.

## Mathematics from Creation

[Paper](../mathematics_from_creation.md)

- [Objects](ReasonProblem/Objects.lean) proves the factorization and uniqueness
  results in §§2 and 4. See `operation`, `canonical`, `least`, `overlap` and
  `count_object`.
- [Consequence](ReasonProblem/Consequence.lean) checks §3. `conservative`
  quantifies over every predicate on old situations. `complete` and `follows`
  concern finite Boolean formulas.
- [Generation](ReasonProblem/Generation.lean) checks the exact role of finite
  generation in induction. See also the
  [counting proofs](#counting-before-space).
- [FiniteSets](ReasonProblem/FiniteSets.lean) constructs membership on count
  codes and checks the laws in §§5–6, through `no_infinity`.
  [Collapse](ReasonProblem/Collapse.lean) proves `categorical`, verifies
  `instance_laws`, constructs the ordinals and checks `example_table`.
- [Stages](ReasonProblem/Stages.lean) uses the `Realized` histories from
  [CountingSpace](ReasonProblem/CountingSpace.lean). See `one_history` and
  `finite_diagram` for simultaneous realization under all space laws.
- [Effective](ReasonProblem/Effective.lean) proves primitive recursiveness for
  membership, pairing, bounded selection, union and power set.
  [Line](ReasonProblem/Line.lean) applies the comparison theorem to give
  `on_line` for one fixed book and all inputs.

## What Changes at Infinity?

[Paper](../what_changes_at_infinity.md)

- [Patterns](ReasonProblem/Patterns.lean) proves `all_patterns`, `single_code`,
  `boolean_closed`, `simple_prefix`, `parity_omitted`, `no_list` and `russell`.
- [Transfer](ReasonProblem/Transfer.lean) defines terms, formulas and both
  interpretations. `transfer` compares truth under all assignments.
  `comprehension` uses predicates available to the surrounding logic.
- [SmallModel](ReasonProblem/SmallModel.lean) constructs the countable family,
  proves `elementary` for all formulas with finite lists of parameters and
  exhibits an omitted predicate in `proper`. The choice used by `select` is
  semantic.
- [Ratios](ReasonProblem/Ratios.lean) verifies the integer and rational
  operations on descriptions. [Cuts](ReasonProblem/Cuts.lean) proves `lub`
  directly by union before `real_line` compares with Mathlib's reals. `read_cut`
  and `unnameable` distinguish the availability of rational questions from the
  availability of a countable system of names.

## The Requirements of a Mathematical Problem

[Paper](../the_requirements_of_a_mathematical_problem.md)

- [Requirements](ReasonProblem/Requirements.lean) defines a problem by its
  permitted results. `fibers` and `cover` characterize sufficient distinctions.
  `all_distinctions` compares every possible grouping for two problems. `row`
  specializes to a single correct result. `joint_image` and `recode` handle
  redundant presentations. `must_differ` concerns facts that cannot all stay
  fixed. `Solves.shared`, `Solves.finite` and `semantic_iff` allow multiple
  possible states and outcomes.
- [Effects](ReasonProblem/Effects.lean) fixes a number of retained states.
  `find_conflict` extracts a minimal set of facts that cannot all stay fixed.
  `hit` characterizes exactly which permissions to change facts suffice.
  `conflict_recode` proves invariance under separate surjective presentations.
- [Stock](ReasonProblem/Stock.lean) uses actual systems of Similarity judgments.
  `unique` and `capacity` apply to every legal final configuration. `initial`
  and `feasible` supply legal witnesses by the converse representation theorem.
  `group`, `tradeoff`, `recoded` and `outcomes` give the sharp bounds.
  `transcript` spells out the added condition for counting ternary answers.
  These results concern possible endpoints. They grant the Observer no
  instruction for placing individuals at coordinates.
- [GCD](ReasonProblem/GCD.lean) proves `same` and `criterion` for all positive
  first operands and all finite menus of positive second operands. `easier`
  compares any two menus. `count` and `required` give the exact state
  requirement and its consequence for arbitrary correct completions.
  `example_menu` checks the eight states for 6 and 10.

The use of choice selects witnesses to statements about sets of solutions.
Computability of those choices is outside the statements.

## Counting before space

[The research note](../counting.md) has two further checks.

- [Counting](ReasonProblem/Counting.lean) compares final matchings and finite
  registers in `matching_iff`. See `induction`, `recursion`, `exact_register`
  and `descends` for the resulting counts and their functions. Theorems
  `disjoint` and `pairs` interpret addition and multiplication before the
  comparison with natural numbers in `standard`.
- [CountingSpace](ReasonProblem/CountingSpace.lean) proves `realizable` for
  every such history using the space paper's continuation theorem.
