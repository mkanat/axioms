# Lean proofs for How Much Work Can a Longer Prescription Save?

[Paper](../how_much_can_a_prescription_save.md) ·
[Proofs](ReasonDescription.lean) · [Audit](DescriptionAudit.lean)

From this directory with the pinned toolchain, run

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonDescription
```

The audit inspects the transitive axiom dependencies of declarations in
`ReasonDescription`. It permits propositional extensionality, classical choice
and quotient soundness.

## All fixed listing conventions and control flows

- `escape` applies the
  [algorithm paper's finite obstruction](../../algorithm/lean/ReasonAlgorithm/Description.lean)
  to any fixed decoding and sequence of tests. It states an equivalence. It does
  not assume that some particular task has no uniform solution.
- `Control.Cmd` describes the next instruction from a control state. A
  `Control.Path` follows actual instructions to a terminal report. To bound the
  possible reports from above, it allows arbitrary read answers and forgets
  geometric restrictions on writes. No bound on loop visits is assumed. `same`
  derives agreement of reports by induction on a completed path. `capacity`
  constructs the injection into a pair of starting choices and a bounded answer
  history. `literal` specializes it to three answers and an address drawn from
  positions of the listing.

## All read-only solutions of the reporting task

`Reports.Joint` quantifies over systems satisfying the space laws on the
designated roles and every strict sign pattern realized in them. A correct
procedure must attain the two reports and the simultaneous work bound.
`Possible` ranges over arbitrary finite question lists, branches, and choices of
first and subsequent procedures. For this task trees describe the action
histories. Sharing a subtree changes neither its questions nor its answers.

- `drawn` checks how an admissible question is answered on an actual system
  constructed from a drawing. `reduction` applies
  [the single-sign theorem](../../relationships/lean/ReasonRelationships.lean)
  simultaneously to both stages. It derives a sign test for each procedure and
  proves the reverse implication by compiling ordinary questions.
- `criterion` proves the cover test for an oddness report and any list of later
  binary reports. It uses
  [the parity lower bound](../../representation/lean/ReasonRepresentation.lean).
  `collect` actually asks each specified question on the constructive side.
- `distinct_reports` counts the readers that must act and encodes a choice of
  entry together with their answers. `keep` builds matching procedures for
  recovering the original signs. `exact_budget` proves both directions for every
  finite entry type, including non-powers of two. `powers` and `eight`
  specialize the inequalities. `single`, `again` and `pass_parity` check the two
  one-reader comparisons.
- `recovery` allows **any first report**. It derives the forced reads of
  independent readers and constructs a matching reader for every position.
  `inspected` and `floor_bound` prove the lower bound on total work.
  `no_rereads` proves the exact criterion for attaining it. `tag_run` constructs
  the records using the actual path. `any_threshold` proves the entry
  requirement for the question of whether anyone favors A by constructing a scan
  and separating the all-B and single-A inputs.

## Complete binary tables

`Literal.Table` fixes the format of §6. `listing` writes a unary header and one
binary position for every field of the table in a fixed enumeration. `size` and
`distinct` check its length and injectivity at a fixed width. `Solves` uses the
same space laws and read counts as the main problem. `lower` applies the general
bound to every such table. `remember` supplies a specific table, `walked` proves
the scan invariant, and `upper` checks its behavior on all inputs. `bit_budget`
characterizes feasibility with a limit on the entire listing, and `eight_bits`
checks the examples.

These are mathematical listings of fixed prescriptions. The proofs use finite
choices to specify branches in advance. They provide no free operation for
interpreting an input supplied as a program.
