# Lean checks for The Costs of Construction, Execution, and Verification

[Paper](../the_costs_of_construction_execution_and_verification.md) ·
[Source](ReasonRelationships.lean) · [Audit](RelationshipsAudit.lean)

Run these commands here with the pinned toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonRelationships
```

The project imports the [algorithm proofs](../../algorithm/lean/README.md).
Their drawing model uses the
[space proofs](https://github.com/mkanat/reasonspace/tree/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f).
Their `Run.three_stages` gives the action counts, depth and stock for sequential
composition in §2.2.

## From checking to finding and back

`Tree` represents finite adaptive read procedures. A question index selects a
ternary answer, and a terminal branch names a report. `Tree.bind_laws` proves
that composing two procedures through that branch adds the reads actually made.
`Tree.verify` redirects the leaves at no extra cost. `Tree.search_ok` and
`Tree.skip_label` prove correctness and the sum bound when any one choice is
left until last. Apply the latter to a most expensive choice to obtain the
saving in §3.1.

## Independent stages

In §3.3, each measured request has its own minimum construction cost. The solver
and checker range over procedures correct on the whole family. Given equal
minimum budgets for decision and checking either report, `Independent.combined`
proves $\max\{M,E\}\leq J\leq M+2E$. The combined budget charges the checker
only for the correct report on each request. `Independent.same_order_iff` proves
that $J$ and $E$ have the same order exactly when $M=O(E)$, using eventual
bounds with integer multipliers.

## What the drawings permit

`one_sign` uses the affine expression for a question in
[Drawing.lean](../../algorithm/lean/ReasonAlgorithm/Drawing.lean). It constructs
valid drawings realizing every strict preference pattern and proves the
single-sign dependence of each question in any fixed finite list.
`Groups.group_drawings` specializes this to one winning group with a single
exception in each other group. It supplies the locality premise of both lower
bounds below. The indices enumerate roles in the proof.

## Adaptive lower bounds

`Groups.walk` follows a branch shared by all remaining possible inputs. The set
of examined positions grows by at most one per read. A group with an unexamined
position can still win, and at least one such group remains.
`Groups.solve_lower` forces at least $(g-1)d$ reads to find the group.
`Groups.verify_lower` forces at least $d$ to check it. Both theorems give actual
choices of the winner and exceptional positions requiring the reads.
`Groups.costs` checks the arithmetic identities of §5.

The conversions from trees to worst-case optima, parallel schedules, truncation
of potentially unbounded procedures, construction arguments, matching group
procedures, combined adversary of §5.4 and applications in §§6–7 are in the
text. See also the [GCD checks](../../gcd/lean/README.md).

The audit checks transitive axiom dependencies of the project's safe
declarations. It permits propositional extensionality, classical choice and
quotient soundness.
