# Lean proofs of observable time

[Time paper](../relational_foundations_of_observable_time.md) ·
[Space From Reason Alone](../../space/space_from_reason_alone.md) ·
[Space proof index](../../space/formalized.md#lean-proof-index)

Run these commands from this directory with Lean 4.36.0.

```sh
lake build
lake test
```

[RelationalTime.lean](RelationalTime.lean) imports the proofs.
[TimeAudit.lean](TimeAudit.lean) checks their transitive axiom dependencies
against the standard Lean foundations and checks that the older geometry and
comparison interface have not been imported.

For a separate kernel replay, run the proof modules one at a time. The combined
replay crashed on this machine.

```sh
lake env leanchecker -v RelationalTime.Observer
for file in RelationalTime/Models/*.lean; do
  lake env leanchecker -v "RelationalTime.Models.$(basename "$file" .lean)" || exit 1
done
```

## What the Observer knows

[Observer.lean](RelationalTime/Observer.lean) gives the two stops, the return
test, the search for the last two points and the request for the new mark. The
instructions refer only to labels and the current Similarity answers. `request`
takes both sides of a change to express the causal trigger. `lastTwo` uses only
the resulting state. The definitions use classical decisions on propositions and
do not implement a numerical simulator.

Change and automatic response are the two additional premises in Section 2.2.
Lean checks the consistency of each stop, which answers stay fixed even for
nested Collections (`Stage.fixed`), which transition triggers the request, and
whether the request can be satisfied. It does not assert that a physical hand
must move or that a cycle takes a specified amount of external time.

## How the space proofs enter

All these declarations belong to `ReasonSpace.Paper`.

- [Answers, Permitted and Rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean)
  specify the answers, permissible questions and laws on finite descriptions.
  The Observer takes these answers directly.
- [Rules.representation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean)
  supplies a drawing for `ranking_spec`. The proof compares drawings using the
  [encoding on lists of shares](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean).
  [RepresentsAll.ratio](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Ratios.lean)
  makes the ordering of point differences independent of that drawing.
- [rules_of_drawing](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean)
  proves that the answers at each clock stop obey the rules.
  [converse](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Drawing.lean)
  supplies the corresponding list comparisons.
  [RepresentsAll.midpoint_test, third and disjoint](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Comparisons.lean)
  interpret the two stops, the ruler extension and the disjoint interval test.
- [RepresentsAll.create and Extends](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean)
  preserve the entire old language during creation. An old label becomes
  `some i`. Only `none` is fresh.

## Proof index

### Sections 3.2 and 3.3

[FiniteReadings.lean](RelationalTime/Models/FiniteReadings.lean) proves two
bounds with different inputs.

- `retained_instants` and `tuple_bound` allow any ordering procedure on the
  retained records. The records come from a finite type.
- `ranking_spec` interprets every point comparison. `point_readings_bound` gives
  the explicit bound including visibility. `point_last_creation` applies to an
  arbitrary sequence of finite domains and complete systems. Any fixed reader
  that separates all visits needs a point outside each proposed final stock.
- `finite_participants` and `bounded_depth_last_creation` include all
  descriptions to any one fixed depth. `snapshot` records the weak answer in
  both orders by including every ordered question. `question_bound` counts
  transcripts of bounded length for any Collection depth.
- `fixed_creations_run_bound` and `no_continuing_rule_set_on_fixed_creations`
  cover branching transition systems with arbitrary hidden state and a finite
  set of observations.

[Observability.lean](RelationalTime/Models/Observability.lean) checks the
three-point example. `Halving.legal` verifies Participation, `point_order`
orders all three positive gaps and `tie_iff` locates the unique tie.
`depth_limit` exhibits visits that agree at any prescribed depth but differ on a
further permissible question.

### Sections 3.1 and 3.4

[Clock.lean](RelationalTime/Models/Clock.lean) constructs `setup` and `after n`.
The fixed row includes both anchors. The indices and the drawing belong to the
proof. `Stage.stops`, `tie_iff`, `entry` and `fixed` check the oscillator and
the invariance of all answers with no contribution from the hand. `fresh`,
`preserves`, `forced_extension` and `placed` check that the requested extension
is free, consistent and forced. `size` counts the three original labels and one
additional label per return.

[ReturnMarkers.lean](RelationalTime/Models/ReturnMarkers.lean) proves
`Stage.reader` for every list presenting the labels, in any order and with
possible repetitions. `Stage.rule` covers all four transitions including both
holds. `cycle_spec` connects the Observer's request to the next actual stage.
`Stage.next_ends` identifies the two points for the next extension.

### Sections 3.5 and 4

In [ReturnMarkers.lean](RelationalTime/Models/ReturnMarkers.lean), `Stage.order`
equates the Observer's strict preference with the order of returns.
`present_iff` proves both directions of the newest-mark criterion.
`Stage.compare_intervals` compares any two forward intervals, including
overlapping and zero-length ones. `Stage.disjoint_duration` gives the single
Collection question for four distinct endpoints.
