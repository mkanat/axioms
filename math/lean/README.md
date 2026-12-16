# Lean checks for The Requirements of a Mathematical Problem

[Paper](../the_requirements_of_a_mathematical_problem.md) ·
[Project](ReasonProblem.lean) · [Audit](ProblemAudit.lean)

The project uses Mathlib and the
[space formalization](../../space/lean/ReasonSpace/README.md). It does not
import a machine, a computational cost model or an axiom permitting Change.

## Running the checks

Use the pinned Lean toolchain in this directory.

```sh
lake exe cache get
lake build
lake test
for file in Requirements Effects Stock GCD Counting CountingSpace; do
  lake env leanchecker -v "ReasonProblem.$file" || exit 1
done
```

The audit requires a nonempty set of declarations under `ReasonProblem`. It
rejects new axioms and checks transitive dependencies against propositional
extensionality, classical choice and quotient soundness.

## What to inspect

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
