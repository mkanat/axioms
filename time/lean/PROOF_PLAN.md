# Lean proofs for Relational Foundations of Time

The time package uses the shared observer axioms and the space package. From this directory, run `lake build +RelationalTime.Observer` to check the observer constructions or `lake build` to check the full paper formalization, including the counterexample. [Time paper](../relational_foundations_of_time.md) · [Shared axioms](../../lean/ObserverAxioms.lean) · [Space proof guide](../../space/lean/PROOF_PLAN.md)

## Clock and witness

| Paper section | What Lean proves |
| --- | --- |
| §3.1 Elementary oscillator | In the equilateral frame, the two fixed differences determined by the stop mark select each turn of the hand uniquely. See `Clock.Persistent.hand_stop_exact`. [Clock model](RelationalTime/Models/Clock.lean) · [Hand stops](RelationalTime/Models/PersistentWitness.lean) |
| §3.2 Persistent witness | `setup_by_creation` and `frame_preserves_seed` verify the initial creations and their rankings. `unique_witness_on_leg` gives the unique admissible position under the held-difference rule on either leg. `never_returns` proves that every nonempty sequence of genuine movements changes the modeled witness position. `followers_exact` verifies the two follower positions. [Observer rules](RelationalTime/Observer/PersistentWitness.lean) · [Geometric proofs](RelationalTime/Models/PersistentWitness.lean) |
| §3.3 Limits of observation | `indistinguishable_returns` exhibits two distinct modeled witness positions at the third and fourth returns with identical rankings on all eight clock creations. `same_static_reading` shows that every finite adaptive reader of strict comparisons and ties on those creations gives the same verdict at those returns. [Counterexample](RelationalTime/Models/Observability.lean) |

Cycle indices and coordinates in these proofs are available to the mathematician. The observer can inspect differences among its creations. Distinguishing arbitrarily many instants from a current observation remains open. [Observer entry point](RelationalTime/Observer.lean)

## Inspection work and finite duration

| Paper section | What Lean proves |
| --- | --- |
| §4.1 Witness ticks | `InspectionTree.run_verdict` identifies the verdict of a traced execution with the verdict from following the answers directly. `checkCongruence_spec` charges exactly one equality inspection for either answer. `InspectionTree.runWithClock_spec` shows that choosing to illustrate the run by cycles adds one ruler endpoint per executed inspection. [Primitive inspections](RelationalTime/Observer/Inspection.lean) · [Cycle illustration](RelationalTime/Observer/Cycle.lean) |
| §4.1 Ruler placements | `Clock.creation_preserves` verifies the old rankings when extending the illustrated ruler. `Clock.occupied_next_endpoint` exhibits a finite planar setup that already holds the proposed next endpoint. An extension preserving those positions must reuse the creation at that endpoint. [Planar ruler model](RelationalTime/Models/Clock.lean) |
| §4.2 Relational duration | `terminal_marker_iff` characterizes when a run fits a given ruler. `finite_run_ruler` gives any two finite runs a common ruler. The first run uses fewer inspections exactly when its endpoint lies between the origin and the second endpoint and differs from the second endpoint. This includes empty runs and uses only the one-dimensional ruler. [Finite duration proofs](RelationalTime/Models/Duration.lean) · [Spatial ruler](../../space/lean/RelationalSpace/Finite/RulerGeometry.lean) |
