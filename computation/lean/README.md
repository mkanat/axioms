# ReasonComputation

This is the Lean companion to
[Computation on a Line](../computation_on_a_line.md). The
[mathematical formalization](../formalized.md) includes the proof index.

## Checking the development

Run from this directory using the pinned Lean and mathlib versions. The
dependency on [ReasonSpace](../../space/lean/ReasonSpace/README.md) uses its
path in this repository. On a fresh checkout, fetch the mathlib cache first.

```sh
lake exe cache get
lake build
lake test
```

[ComputationAudit.lean](ComputationAudit.lean) checks the quantifier order of
the universal machine theorem and the arbitrary finite prefix theorem. It also
inspects the transitive axiom dependencies of the public declarations. Only
propositional extensionality, classical choice and quotient soundness are
permitted. To replay the modules in the kernel individually, run

```sh
for file in ReasonComputation/*.lean; do
  lake env leanchecker -v "ReasonComputation.$(basename "$file" .lean)" || exit 1
done
```

## What to inspect

- [Line](ReasonComputation/Line.lean) relates midpoint and Similarity tests to
  real coordinates in a representing drawing.
- [Stack](ReasonComputation/Stack.lean) separates the individual being
  referenced from the word it represents. Every retained predecessor has an
  individual label.
- [Controller](ReasonComputation/Controller.lean) implements the finite
  statements of mathlib's four-stack machine. The statement interpreter operates
  on references. Lists appear in its correctness proof.
- [Runs](ReasonComputation/Runs.lean) verifies every permitted finite run and
  constructs a matching run for every source run. Only finitely many control
  locations are available for a given program.
- [Universal](ReasonComputation/Universal.lean) fixes one interpreter before
  choosing the program or input. It also proves that stack depth is limited by
  the number of individuals and that undefined computations admit arbitrarily
  long finite prefixes.

The proofs concern the existence and correctness of the construction. The
universal table is obtained by an existence theorem. This package does not print
that table or implement a command-line evaluator.
