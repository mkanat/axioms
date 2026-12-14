# Lean proofs for Relational Foundations of Observable Time

The time package uses the shared observer axioms and the space package. From
this directory, run `lake build +RelationalTime.Observer` to check the observer
constructions or `lake build` to check the full paper formalization, including
the fixed-domain impossibility theorem and the clock with return marks.
[Time paper](../relational_foundations_of_observable_time.md) ·
[Shared axioms](../../lean/ObserverAxioms.lean) ·
[Space proof guide](../../space/archived/lean/PROOF_PLAN.md)

The observer specifies the hand stops by ties, the follower by betweenness and a
tie, and the new return mark by extending the track by the reference difference.
The observer target checks that the model’s coordinate records and return
indices are unavailable to these rules.
[Hand stops](RelationalTime/Observer/Clock.lean) ·
[Follower](RelationalTime/Observer/PersistentWitness.lean) ·
[Observer import check](RelationalTime/Observer.lean)

## Clock and witness

| Paper section              | What Lean proves                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §3.1 Elementary oscillator | `Clock.stops_for_any_mark` gives both unique, strictly ordered turns for every permitted stop mark on the constructed frame. `seed_clock_for_any_mark` specializes this to the generated frame and checks entry into the near tie on both legs. `near_stop_test_on_base` covers intermediate hand positions and `travel_between_stops` gives the leg length for each choice. `Persistent.hand_stop_exact` identifies the two positions in the concrete oscillator used for the counterexample. [General hand stops](RelationalTime/Models/ClockStops.lean) · [Concrete oscillator](RelationalTime/Models/PersistentWitness.lean) |
| §3.2 Persistent witness    | `setup_by_creation` and `frame_preserves_seed` verify the initial creations and their rankings. `unique_witness_on_leg` gives the unique admissible position under the held-difference rule on either leg. `never_returns` proves that every nonempty sequence of genuine movements changes the modeled witness position. `followers_exact` verifies the two follower positions. [Observer rules](RelationalTime/Observer/PersistentWitness.lean) · [Geometric proofs](RelationalTime/Models/PersistentWitness.lean)                                                                                                             |
| §3.3 Limits of observation | `indistinguishable_returns` exhibits two distinct modeled witness positions at the third and fourth returns of the concrete clock whose stop mark is one-third of the way along the side. All comparisons on its eight creations agree. `same_static_reading` shows that every finite adaptive reader of strict comparisons and ties on those creations gives the same verdict at those returns. [Counterexample](RelationalTime/Models/Observability.lean)                                                                                                                                                                      |

`later_creation_of_distinct_readings` requires new creations even for readings
that are merely pairwise distinct. `later_creation_on_run` applies this result
to strictly later readings along one run with infinitely many returns. Even if
the visible subset changes, the current identities and their comparison answers
can give only finitely many readings within any fixed finite stock. Strict
advance requires a creation outside that stock at a later return.
`finite_readings_recur` finds indistinguishable returns after any proposed last
creation. `no_strict_clock_on_fixed_creations` rules out a strictly increasing
reading. [General theorem](RelationalTime/Models/FiniteReadings.lean)

`advances_on_runs_iff_steps` checks a reading against all reachable transitions
of any rule set. `can_continue_iff_finite_runs` treats the separate requirement
that the clock can keep returning. `repeated_observation_rules_out_reading`
excludes every snapshot reader if one reachable run repeats an observation.
`fixed_creations_run_bound` bounds the number of snapshots on even a finite
successful run, and `no_continuing_rule_set_on_fixed_creations` rules out
indefinitely advancing readings for any rules acting on a fixed finite
observable domain. [Rule-set proofs](RelationalTime/Models/FiniteReadings.lean)

### §3.4 Rule-governed creation and readable returns

The Axiom 7 rule `onHandChange` calls for creation on entry into the near-stop
tie. `NextMark` specifies where to place the creation. `nextMark_exact` proves
that exactly one position in the generated plane satisfies those relations.
`markOnEntry` finds the current tip by comparing the presented clock parts and
specifies the frame line and the circle at that tip. `markOnEntry_constructs`
executes the space paper’s finite construction and proves its only new point is
the endpoint specified by `nextMark_exact`. `occupied_return_mark` exhibits an
extended setup in which this very endpoint is already occupied.
[Finite construction](RelationalTime/Models/MarkConstruction.lean)

The model records each action with `respond`. `atStop_iff` and
`respond_on_swing` derive the trigger from the hand and fixed references.
`creation_preserves`, `clock_preserved`, `positions_constructible`, and
`step_copies_CA` verify the joint configuration of the eight clock creations and
the ruler marks. `one_mark_per_return` follows both legs of every cycle from
setup. `read_from_apparatus` filters a complete presentation of the clock by the
known setup identities. `readLatest_correct` finds the latest retained mark
using current comparisons, and `ordered_returns` orders any two completed
returns in the later snapshot. The indices enumerate returns in the proof. A
tick in this construction is one completed return.
[Observer rule and reader](RelationalTime/Observer/ReturnMarkers.lean) ·
[Construction and correctness](RelationalTime/Models/ReturnMarkers.lean)

### §3.5 Using the time track to set positions

The second counterexample uses a rule watching the first return mark.
`first_mark_stays_tied` shows that its difference from the origin still ties the
frame interval at every subsequent return. `retained_marks_fixed` checks that
each old track creation keeps its position through a swing and an extension.
`advancing_mark_iff_latest` proves both directions of the uniqueness theorem.
Choosing a held track point that is farther from the origin than the preceding
choice at every return forces the latest point at every stage, starting from the
origin. `whole_track_grows` verifies the alternative reading by proper
inclusion.
[Retained marks and uniqueness](RelationalTime/Models/ReturnMarkers.lean)

For a finite family, `run` follows the hand, the track, and the positions the
driven creations acquired on departure. `Assembly.step_marks` and
`Assembly.step_positions` verify both responses on each leg.
`Assembly.return_preserves` proves that adding a mark preserves every old
comparison at the return position, including those involving driven points.
`run_entry_and_departure` and `run_moves_on_departure` verify that each driven
point holds its position on entry and takes the new target on departure.
`read_from_assembly` checks the same arrival procedure on a presentation that
includes the fixed references and driven creations.
[Combined execution and reader](RelationalTime/Models/ClockDriven.lean)

## §4 Elapsed time on the return track

`elapsed_returns_iff` proves that comparing the differences between two pairs of
held track marks orders the intervals by the number of completed returns they
span, including intervals of zero length. `equal_elapsed_returns_iff` verifies
the direct tie for equal elapsed intervals. The enumeration belongs to the
proof. [Elapsed returns](RelationalTime/Models/ReturnMarkers.lean)
