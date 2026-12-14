# Lean proof plan for Relational Foundations of Cryptography

Formalize the claims of the
[cryptography paper](../relational_foundations_of_cryptography.md). The space
proof guide covers the geometric prerequisites and their mathlib
interpretations. The time proof guide covers the oscillator, witness, and
observable return track.
[Space proof guide](../../space/archived/lean/PROOF_PLAN.md) ·
[Time proof guide](../../time/lean/PROOF_PLAN.md)

## When a claim counts as derived from the axioms

Cite axioms by their numbering in the space paper (§2, Axioms 1–5) and the time
paper (§2.2, Axioms 6–7). The shared Lean file lists all seven, identifies their
current formal representations, and provides direct decisions for strict order
and equality of differences, and defines the ranking-preservation premise used
by the observer proofs. [Shared observer axioms](../../lean/ObserverAxioms.lean)

Mark a paper claim **derived from the axioms** only when every operation the
observer must perform and every premise about its capabilities traces back to
the seven axioms and space §2.1, directly or through earlier Lean proofs. For
secrecy claims, identify each use of the approved private-observer setup. For a
conditional theorem, record its hypotheses and prove they hold before applying
it to a particular observer construction.

When transferring a result from a numerical model or mathlib to the observer,
cite the Lean proof that the observer can construct the relevant objects and
that its operations have the interpretation the result requires. Record any
missing link as an open proof obligation. If a step requires a new assumption,
stop immediately and present that step and the premise it needs to the user.

## Where to resume

**Communication, §§3–4.3.** Section 3 specifies visibility for each protocol. An
observer can be unaware that another’s creation exists. Postulate E specifies
who knows the private choice and which message–law pairings are initially
possible. `public_setup_same_plane` proves that adjoining designated outputs of
a finite setup from the seed leaves the reachable plane unchanged. Every
observer can observe a sufficient public frame at every stage.
`frame_through_placements` preserves every public frame position and primitive
answer at each finite prefix. `hidden_midpoint` exhibits two histories with
identical public frame observations in which the sender has different creations.
`PresentedPoint.no_initial_view_rule` shows why the finite comparisons with the
frame vertices need further context. With three reproducible segments from
noncollinear frame points, `reproduce_exact` constructs the unique position.
`reproduce_intersection` verifies that observers using corresponding line
endpoints, circle centers, and compass openings obtain exactly the same
intersection positions. For every point of the seed-generated domain,
`PositionMessage.exchange` proves exact communication by an ordered presentation
of two distinguished public creations. The recipient can have a different
private catalog. `sendPosition_eq_iff` proves that two senders transmit the same
sequence exactly when their positions coincide in the shared frame. The search
runs directly from each sender’s local point. This result concerns the sequence
itself. The transcript also includes observable changes of the frame and charged
costs as specified by the access grade.
[Private midpoint](RelationalCrypto/Models/PrivateCreations.lean) ·
[Counterexample](RelationalCrypto/Models/PresentedPoint.lean) ·
[Three segments](RelationalCrypto/Models/Communication.lean) ·
[Exact exchange](RelationalCrypto/Models/PositionRecord.lean)

**Transcripts and security, §4.3.** `sound_iff` proves the compatible-instance
criterion by replaying the entire adaptive run. `queryProtocol` records public
initial data, answers, visible changes and elapsed work under the four access
grades. It checks proposed inverse queries against public target positions and
scores forward freshness after execution. `completed_call`, `pending_call`, and
`call_at_two_horizons` verify which observations of the same call are available
at an earlier and a later witness point. `regimes_disjoint` uses the actual
law–tuple instance to separate Regimes 1 and 2. `refute_uniform` and
`refute_worstCase` distinguish the witnesses needed against the two lower bounds
in Principle 1. `formZero_regimeOne` applies the definition to every nonconstant
single-message predicate of Form 0 with ciphertext-only access. These
definitions quantify over a protocol’s permitted implementations and prove no
lower bound for a reusable cipher.
[Public transcripts](RelationalCrypto/Observer/Transcript.lean) ·
[Security and budgets](RelationalCrypto/Models/Secrecy.lean)

**Replies still pending, §4.3.** `pending_iff` characterizes which candidate
calls match a pending observation at a given inspection budget.
`fixed_padding_keeps_plaintexts` proves that each admissible Form I message has
a compatible shift through the common public prefix and the query at the origin
is fresh. `pending_disk_verdict` verifies the contrasting implementation. The
encryptor compares the shift length with the radius and presents one of two
known creations. When the ciphertext is the origin, recognizing the creation
settles disk membership while the call is pending.
[Pending observations](RelationalCrypto/Models/Secrecy.lean) ·
[Form I examples](RelationalCrypto/Models/Translation.lean)

**Affine reconstruction and the scope of Theorem 1(3).** `fixed_frame` and
`reconstruct` show that a direction-preserving map on the coordinate plane is
determined by three pairs when both triples are noncollinear. Square-root
closure forces the induced field map to preserve order, and rational density
forces it to fix every coefficient. `reconstructPoint_spec` verifies the record
procedure for transferring the target’s coordinates back to the plaintext frame.
In the forward-only interpretation of the parenthetical definition in §4.4,
`into_one_line` and `one_line_preserves` give an injective counterexample on the
seed-generated plane: every image line determined by two endpoints is the same
line, which is parallel to itself by §4.3. `one_line_ambiguity` exchanges two
unsampled inputs while preserving all known outputs. `rulerEncoding_spec` and
`wordMarks_injective` verify how the observer can implement an encoding onto
ruler positions using the canonical position messages.
[Affine proofs and counterexample](RelationalCrypto/Models/AffineCollapse.lean)
· [Observer constructions](RelationalCrypto/Observer/AffineFrame.lean)

**Theorem 1(3) on the generated plane.** The paper uses the usual invertible
affine class. It also states the stronger reconstruction result from forward
preservation of parallel directions when the three known pairs give triangles on
both sides. `generated_reconstruction` obtains the coordinate field for the
given seed and setup, derives the field-map hypotheses from relational tests and
proves that the observer returns the unique preimage. `affineMap_directions` and
`affineEquiv_triangle` verify the correspondence for mathlib affine
equivalences.
[Generated reconstruction](RelationalCrypto/Models/GeneratedReconstruction.lean)

**Isometries and similitudes.** `isometry_scales` and `eudoxus_scales` derive
the common squared-distance scale from congruence or from equimultiple
comparisons and a noncollapsed known base. `equilateral_oriented` proves that
the supplied orientation determines the third image point. `recover_spec`
verifies recovery from the two presented pairs and any emitted ciphertext with
an arbitrary hidden preimage. The observer calls no oracle and computes the
scale from the known bases.
[Observer](RelationalCrypto/Observer/Similarity.lean) ·
[Proofs](RelationalCrypto/Models/Similarity.lean)

**Translation and folding.** `Translation.place_spec` and `midpoint_iff`
identify the observer’s placement with the shared-midpoint construction and
mathlib’s displacement action. `unique_key`, `regimeOne`, `reused_iff`, and
`reuse_leaks` give the exact single- and two-message claims of Theorem 2,
including zero displacement. For Form II, `Fold.place_spec`, `mirror_mem`,
`preimages`, and `fails_betweenness` verify the construction, the two interior
branches, the single fixed crease point and a failure of betweenness.
`every_line` realizes an arbitrary crease using equilateral tips.
`unfoldChain_spec` enumerates all preimages, with at most $2^n$ candidates at
depth $n$. [Translation](RelationalCrypto/Models/Translation.lean) ·
[Folding](RelationalCrypto/Models/Fold.lean)

**Reversible compass ciphers, §§5.3–5.4.** `anchor_opening`, `unique_result`,
`swing_spec`, and `quarter_comparison` verify the interior-anchor chord bound,
the two oriented intersections, the observer's record-based branch selection,
and the geometric comparison with a quarter-turn marker.
`Circle.realizes_rotation` connects the actual finite construction in either
public orientation to a permutation of the generated circle. `decrypt_chain` and
`decrypt_modulated_chain` prove Theorems 3–4 for the specified rounds at every
finite depth. `twoRound_chord` proves the shared-coordinate identity.
`modulate_noncentral`, `modulate_injective`, and `distinct_nonces` verify Lemma
3 and Theorem 4's nonce claim. The whole-stock implementation of the schedule
and its inspection bound are proved below.
[Observer swing](RelationalCrypto/Observer/ChordSwing.lean) ·
[Compass geometry](RelationalCrypto/Models/ChordSwing.lean) ·
[Circle ciphers](RelationalCrypto/Models/CircleCipher.lean)

**Three-round chosen-inverse test.** `placeTransfer_spec` realizes an oriented
rotation from public points. `public_probes` constructs three distinct query
points, `preliminary` proves the honest preliminary check always succeeds, and
`completed_identity` proves the oriented displacement and chord equality after
the inverse reply. `query_bound` covers all possible response paths.
`family_passes` and `outsider_fails` verify both sides of the completed
transcript test.
[Three-round probe](RelationalCrypto/Observer/ThreeRoundProbe.lean) ·
[Correctness](RelationalCrypto/Models/ThreeRounds.lean)

**Quarter turn and lifts, §5.3.** The designated marker is verified by
`reference_quarter`, `diameter_hits`, `back_fixed_iff`, `auxiliary_hits`, and
`marker_branches`. These identify the finite intersections, the antipode branch,
and the forward marker for either orientation. `driven_angle` identifies two
actual compass swings with their angular formula. `nonaffine_one` through
`nonaffine_four` and `nonaffine_every_lift` rule out any affine lift at those
depths for off-center anchors.
[Quarter turn](RelationalCrypto/Models/QuarterMarker.lean) ·
[Angular representation](RelationalCrypto/Models/AngularSwing.lean) ·
[Covering and non-affinity](RelationalCrypto/Models/LiftNonaffinity.lean)

**Fixed-depth sensitivity, §6.1.** `state_sensitivity` and `joint_sensitivity`
prove the bounds for encryption and decryption. `factors_closed` gives the
formula for the recurrence. `polar_scale`, `polar_chord`, and `chord_eq_max`
identify the metrics in physical length units. For Proposition 3(3),
`physical_sharpness` supplies distinct constructible interior anchors and
constructible test directions. `sharp_both_metrics` proves strict approximation
of the upper bound in both metrics, forward and inverse.
[Fixed-depth bounds](RelationalCrypto/Models/FixedDepth.lean) ·
[Corollary 2](RelationalCrypto/Models/AnchorSensitivity.lean) ·
[Sharpness witnesses](RelationalCrypto/Models/CircleCoordinates.lean)

**Stretch and collapse, §6.1.** `chain_principal_stretch` computes the
reciprocal stretch from the derivatives of the forward and inverse maps. It uses
mathlib’s singular values, the orthonormal eigenbasis of the Gram operator, and
the product formula for the determinant. `recovery_fails_iff` proves the
finite-scale criterion. `ripple_slope` and `ripple_recovery` give the derivative
and finite-scale estimates in the paper’s comparison example.
`generated_antipodal_collapse` proves Theorem 6 on the generated plane for
arbitrary congruent public circles and any positive interior margin. Both
antipodes are constructible. The same sequence works at every depth and avoids
every earlier physical anchor, even for overlapping disks. The proof steers each
successive target gap into a shrinking interval. `Realizes.forward_spec` and
`Realizes.backward_spec` connect actual compass runs with their angular
evaluations. [Principal stretch](RelationalCrypto/Models/PrincipalStretch.lean)
· [Steering](RelationalCrypto/Models/AnchorSteering.lean) ·
[All prefixes](RelationalCrypto/Models/AntipodalCollapse.lean) ·
[Generated-circle transfer](RelationalCrypto/Models/RealizedCircleChain.lean)

**What observations determine, §4.3.** `transcript_ambiguity` gives an exact
ambiguity witness on any reached view. `bijection_iff_preimages` and
`predicate_iff` distinguish recovery of the whole map, one plaintext, and a
verdict. `ciphertexts_compatible_iff` admits exactly those bijections whose
inverse tuple is admissible. `known_pairs_iff` tests each rival on the sampled
inputs. Among all bijections, `all_bijections_iff` proves that at most one input
may be left unsampled for full identification. `lawOfPair_correct` implements
recognition of the Form 0 law by identity, and `known_pair_recovery` implements
the Form I reconstruction using the displacement between the known points.
`reused_disk_unrecoverable` covers every ciphertext pair, including repeats.
`pending_repeated_disk` preserves both verdicts during the public delay.
`marker_leaves_two_laws` exhibits two different translations surviving either
revealing marker, and `off_target_inverse` proves recovery by a permitted
inverse query. These results concern information supplied by the view. Geometric
reconstruction costs are accounted for separately.
[General criteria](RelationalCrypto/Models/LawRecovery.lean) ·
[Form 0](RelationalCrypto/Mask.lean) ·
[Translation and disk examples](RelationalCrypto/Models/Translation.lean)

**Family membership, §4.3.** `membership_verdict_iff` checks membership against
all bijections that replay the view, including outsiders. `failed_test_excludes`
proves the consequence of a failed invariant. `ThreeCreations.passes_iff`
characterizes the permutations fixing the first of three creations.
`same_reply_different_families` exhibits the same reply certifying membership in
the two-law family and leaving membership in the singleton family open. In §5.3,
`outsider_matches` realizes the exact forward and inverse pairs of every finite
adaptive run by a permutation that fixes all points outside a finite set. The
resulting law fails the three-round preliminary test on a fresh first
coordinate. Elapsed work and visible setup changes are outside this query
interface.
[Three-round ambiguity](RelationalCrypto/Models/FamilyMembership.lean)
[Law recovery and membership](RelationalCrypto/Models/LawRecovery.lean)

**Signed-swing inspection count, §5.3.** `receive_correct` starts at the three
seed creations and takes the seven input positions as §3 presentations. It
constructs the needed points and executes the compass schedule for both
orientations and signs. The base, antipode, and remaining starts take one,
three, and four stock scans respectively. `scan_accounting` counts the actual
questions, including early rejection of a candidate. `base_iff_count` proves
that the public size of the stock and the individual swing's reading cost
together identify a base start. `receive_inspection_bound` proves at most 145
inspections, independently of the lengths of the presentations.
[Observer procedure](RelationalCrypto/Observer/ScheduledSwing.lean) ·
[Correctness](RelationalCrypto/Models/ScheduledSwing.lean) ·
[Stock and work bounds](RelationalCrypto/Models/ScheduledWork.lean)

**Complete compass calls, §§5.3–5.4.** `Program.run_verified` checks each actual
Axiom 4 question against the ranking of the drawing where it is asked.
`run_chain` proves the evaluation at arbitrary depth, with at most
$2m[8(N+18m)+1]$ inspections for $m$ rounds and $N$ initially held creations.
The second swing takes the first swing’s actual output. Form IV places the
translated nonce component and then the midpoint, retaining their positions for
the next swing. `undo_chain` recovers the original components whenever each
round fixes its driver and any nonce component, as every paper round does.
`presented_chain` proves the optional padded implementation returns the same
output with exactly the public count for any given numbers of input roles and
rounds. Its theorem concerns completed counts.
[Observer](RelationalCrypto/Observer/CompassProgram.lean) ·
[Chain correctness](RelationalCrypto/Models/CompassChains.lean) ·
[Public allowance](RelationalCrypto/Models/CompassAllowance.lean)

**Bisection work, §4.4.** `metered_localization` verifies termination,
containment, and the strict tolerance on the same execution whose work is
counted. `width_question` checks the actual pair of held differences at each
stopping test. With presented output records, the total is the sum of all
returned oracle inspection counts plus one local comparison per halving and one
final comparison. [Observer search](RelationalCrypto/Observer/SearchWork.lean) ·
[Correctness and inspection counts](RelationalCrypto/Models/SearchWork.lean)

**Where to resume.** The family-membership, compass-evaluation and plane-search
obligations are verified. The fixed-depth certificates and examples below narrow
the remaining questions to growing worst-case bounds on specified tasks and
equality leakage at other Form IV nonce spacings.

**Signed swing from presented inputs, §5.3.** A quarter turn fixes the center,
sends the backward quarter to the base, and sends the base to the forward
quarter. `quarter_distances` and `quarterRecord_spec` prove that the three
transported differences specify the marker uniquely by §3 trilateration. This
also handles a zero difference at a frame vertex. `swing_from_presentations`
verifies that actual input words yield placement instructions for the marker and
both candidate endpoints. The resulting comparison on the extended drawing picks
the correct endpoint for either sign with one final strict inspection. This
procedure uses trilateration. The whole-stock execution above verifies the
paper’s bisector and reflection construction.
[Observer procedure](RelationalCrypto/Observer/PreparedSwing.lean) ·
[Correctness and final inspection](RelationalCrypto/Models/PreparedSwing.lean)

**Inspection ruler, §4.1.** `checkCongruence_spec` charges one comparison for
either outcome. `terminal_marker_iff` and `finite_run_ruler` compare finite
executions, including empty ones, by betweenness on a common ruler.
`marks_if_one_return_per_inspection` identifies the illustration’s terminal
record with the observable clock’s retained marks when one cycle is scheduled
per inspection. [Execution trace](RelationalCrypto/Observer/InspectionWork.lean)
· [Finite ruler and cycle proofs](RelationalCrypto/Models/InspectionRuler.lean)

**Inspection accounting, §§4–5.** The ruler tallies witness coherent Axiom 5
choices in the proof. The observer directly compares held differences under
Axiom 4. `scan_spec` counts both locus tests on actual candidates, including
early rejection, and `scan_intersection` gives the corresponding geometric
membership theorem. `choose_constructed_hit` selects the requested point from an
actual circle intersection given the held quarter marker. `selection_clock`
records the single question and the clock-only cycle. `chain_inspections` adds
both selections in every double swing to the preparation traces. `scanHeld_spec`
gives the exact cost of scanning every held creation once for the first locus
and testing the second only on survivors. `fresh_iff_missed` shows that the
subsequent geometric step creates precisely the missing common points. With a
held quarter marker, `selectHeld_swing` returns the correct signed endpoint
exactly when both endpoints are already present, and performs one further
comparison exactly in that case. On the equilateral seed, `preserves_seed` and
`both_intersections` verify the complete ranking chosen for the new opposite
tip. `seed_work` gives two exact costs for this same construction. Scanning the
three vertices uses five equality inspections. Reusing the tip known from the
seed construction uses none. Both procedures create the missing tip. For general
finite drawings, `intersection_places` verifies an explicit creation or reuse
and the full rank choices at each admissible intersection. `compile_executes`
proves that executing those choices gives exactly the identities and the
comparison table used by the catalog implementation. `Places.run_spec` verifies
the final positions and ranks, and `Places.preservesRanking` checks the shared
Axiom 5 interface. `present_generated`, `Drawing.load_realizes`, and
`circles_from_presentations` connect §3 input words to the two-circle
instructions without consulting the sender’s drawing.
[Placement instructions](RelationalCrypto/Observer/IntersectionPlacement.lean) ·
[Correctness from the presented positions](RelationalCrypto/Models/IntersectionPlacement.lean)
With the public base as input and its chord to the forward quarter as opening,
`publicBaseSwing_cost` proves that the four-point scans give the same signed
endpoint in eight or seven inspections according to which circle is tested
first. The whole-stock procedure above supplies and scans the required creations
on each branch.
[Seed construction](RelationalCrypto/Observer/SeedIntersection.lean) ·
[Ranking and cost proofs](RelationalCrypto/Models/SeedIntersection.lean)
Proposition 2 counts oracle calls. Reusable-cipher work lower bounds are
deferred.
[Candidate and swing proofs](RelationalCrypto/Models/SwingInspections.lean) ·
[Chain counts](RelationalCrypto/EvaluationCost.lean)

## Assumptions and corrections

- Start with Axioms 1–5 in §2 of the space paper (and the approved coherence
  conditions in §2.1) together with Axioms 6–7 in §2.2 of the time paper. Axiom
  5 lets the observer choose the rankings of new differences while preserving
  all old comparisons. Axioms 6 and 7 cover variation and coupled variation.
- The approved protocol setup allows private creations and keeps sufficient
  geometric reference creations observable to all parties at every stage.
  Postulate E supplies the private active law and the initial possibilities. For
  a secrecy construction, exhibit the possible message–law pairings and each
  observer’s view, as the Form 0 proof does. Distinguish this choice of setup
  from a claim about every pair of observers.
- Fix errors in the paper as formalization reveals them, keeping edits local.
  Stop and ask the user before changing an axiom, introducing a new axiom, or
  relying on any additional assumption. The existing ambient Euclidean model in
  space §§4.1–4.2 is a conditional construction.
- Inspecting strict order or equality of two differences costs one tick per
  question. Identity already given by the creations costs zero difference
  inspections. Ciphertexts are presented configurations of creations. Letters in
  the paper belong to the notation. For lines, circles, and intersections, give
  an observer construction, verify its result, and count every inspection it
  performs. Apply this rule inside oracle calls. A lower bound quantifies over
  all deciding procedures permitted by the stated access grade.
- Use mathlib for proofs and for interpreting what the observer constructs.
  Track what the observer can actually create, compare, and compute. A
  conditional theorem can keep its stated hypotheses visible, as with
  Proposition 4’s error budget and snapping rule.

## Verified in Lean

### Observer constructions

Import `RelationalCrypto.Observer` for the constructions below. Its geometric
operations take creation labels, comparisons of pairs, and finite records of
marks. On the ruler, each mark extends the record by one created endpoint.
[Observer entry point](RelationalCrypto/Observer.lean)

| Scope             | Result                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| §3, Proposition 1 | `selectOutput_eq_encrypt` checks that keep and swap select the stated output using identity alone. With Postulate E’s possible message–law pairings, Form 0 decrypts exactly. Every candidate message is compatible with a single ciphertext, and the authorized view determines the world. `formZero_reuse` proves that equality is exactly what reusing one law reveals about two messages. [Mask](RelationalCrypto/Mask.lean) · [Compatibility under reuse](RelationalCrypto/Observer/Compatibility.lean) |

### Model and interpretation theorems

Import `RelationalCrypto.Models` for the external arguments. A table size can
index an induction, and coordinates can verify an algorithm once its inputs have
a numerical interpretation. Using a coordinate operation in a proof from the
axioms requires a corresponding observer construction and a proof that the two
agree. [Models entry point](RelationalCrypto/Models.lean)

| Scope              | Result                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| §4.4, Theorem 1(4) | `fresh_ratio_tolerance` creates both endpoints for any positive ratio of mark counts in the initial grid unit. `chosenQuery_correct` derives the side query for increasing and decreasing laws. `search_bound` bounds outward probes and `search_and_localize` verifies the executable search followed by halving on the ruler. `run_localizes` gives containment, strict tolerance, and the least halving count for this procedure. `bisect_localizes` also handles an incommensurable tolerance given an ordinal test that represents it and persists under refinement. `scheduled_query_ticks` gives the oracle contribution when every query executes the same record of inspections. `placeRuler_spec` places all the ruler endpoints on any directed plane line. `copyTolerance_spec` makes two fresh plane creations carrying any chosen positive difference. `localize_plane_segment` proves strict localization with that difference as the stopping tolerance, including incommensurable lengths. `search_plane` verifies outward search followed by bisection for an injective betweenness-preserving law given its actual query responses and an input domain containing the marked ruler. `rational_ruler_mem` places every rational subdivision of any directed base in the least intersection closure. `search_constructible_line` therefore needs no separate domain hypothesis for the oracle’s ruler inputs. [Bisection](RelationalCrypto/Bisection.lean) · [Plane ruler](RelationalCrypto/Models/PlaneRuler.lean) |

### Cryptographic correspondences and conditional results

| Scope                           | Result                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §§3 and 5, compatibility        | `single_iff_pretransitive` and `reuse_iff_pair_orbit` give the transitivity and pair-orbit correspondences. `unique_translation` and `translation_reuse` specialize the results to translations on an additive torsor. The Form I construction and transcript proof above give the specialization on the generated plane. [Compatibility](RelationalCrypto/Compatibility.lean)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| §§3.2 and 4.3, Form 0 reuse     | `reused_equality_from_identity` derives plaintext equality from the observed equality of the outputs, with an empty difference-inspection record. `reused_equality_one_inspection` verifies an alternative procedure that compares the output difference to self-difference. The first-question lower bound applies only to a decision tree that receives no input-dependent information before a question. [Form 0 costs](RelationalCrypto/EvaluationCost.lean)                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| §4.1 and §5.3, inspection costs | `Call.inspectionTree_elapsed` identifies a call’s inspection count with the number of intervals in its illustrative ruler. For the high-level signed swing, `swing_instructions` and `round_instructions` count 14 listed instructions per swing and 28 per double swing. `swing_explicit_inspections` shows that each branch explicitly compares two differences once, at branch selection. The actual branch selector works in either enumeration order. A completed Form III chain uses two selection inspections per round plus its preparation inspections. At the public base the four-point scans in `publicBaseSwing_cost` give exact totals of eight and seven on the same input. For the whole-stock implementation, `receive_inspection_bound` gives a uniform upper bound and `receive_correct` gives the exact count on each input. [Evaluation costs](RelationalCrypto/EvaluationCost.lean) |
| §6.2, Proposition 4             | `exact_run` and `reliable_recovery` prove the round and inverse-chain conclusions for observations satisfying the stated margin and snapping conditions. [Recovery](RelationalCrypto/Recovery.lean)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |

## Scope of the paper proofs

| Section                        | Verified scope                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **§4.4. Collapse**             | The three geometric reconstruction algorithms and the bisection bounds are verified above. Theorem 1 counts oracle queries for reconstruction. In its plane-ruler search, `metered_localization` accounts separately for local inspections and variable oracle work.                                                                                                                                                                                          |
| **§5.3–4. Reversible ciphers** | Lemmas 1–3, Theorems 3–4, and the one- and two-round identities are verified above. Every lift through four rounds is non-affine. The designated swing has an exact scan count on every valid input. Complete calls with retained intermediate creations, Form IV modulation, and a fixed completed-count implementation are verified by `run_chain` and `presented_chain`. The completed chosen-inverse test and its violating bijection are verified above. |
| **§6. Precision and recovery** | Proposition 3, Corollary 2, the reciprocal principal stretch in Theorem 5, the finite-scale criterion, and Theorem 6 are verified above. Proposition 4 gives the conditional noisy-round induction.                                                                                                                                                                                                                                                           |

### Public records, key supply, and fixed-depth leakage

- `supplied_midpoint_verdict` verifies the same public midpoint fact with an
  empty inspection trace or one direct difference inspection.
  [Position records](RelationalCrypto/Models/PositionRecord.lean)
- `history_embedding`, `binary_key_count`, and `finite_nonce_mask` verify the
  number of compatible keys and a single finite key that fits any proposed
  history at distinct nonces. `repeated_disk_one_call` proves the matching
  zero-call obstruction and fresh one-call decision for translations.
  [Key supply](RelationalCrypto/Models/KeySupport.lean) ·
  [Translations](RelationalCrypto/Models/Translation.lean)
- `threeRounds_moves_first` gives the one-forward-call test.
  `Realizes.certificates`, `public_probes`, and `positive_resolution` give the
  all-depth test, a bijection that fails it, the ciphertext-only proximity
  certificate, and constructible witnesses on sufficiently fine domains.
  [Three rounds](RelationalCrypto/Models/ThreeRounds.lean) ·
  [Fixed-depth tests](RelationalCrypto/Models/CircleTests.lean)
- `close_nonce_certificate` and `unequal_transcript` verify the Form IV
  certificate for the actual modulated permutations at a fixed schedule,
  uniformly over the interior anchors. The latter theorem realizes distinct
  constructible nonces arbitrarily close to the given nonce.
  [Nonce separation](RelationalCrypto/Models/NonceSeparation.lean)
- `prescribed_realizes`, `prescribed_separation`, and `prescribed_chord_margin`
  give a constructible sequence with a positive exact-state separation at every
  depth. `QuarterDecoder.turn`, `in_arc`, and `reliable` verify the
  four-representative example with new noise and snapping each round.
  [Prescribed anchors](RelationalCrypto/Models/PrescribedAnchors.lean) ·
  [Quarter-turn decoder](RelationalCrypto/Models/QuarterDecoder.lean)

### Known pairs, localization, and precision

- With four exact addresses in a shared catalog, `supplied_records_verdict`
  proves that arithmetic gives the same equality or strict-order answer as a
  direct question. The record calculation has an empty local inspection trace
  and the direct question has one entry.
  [Position records](RelationalCrypto/Models/PositionRecord.lean)
- `single_output_verdicts` proves that every initially nonconstant plaintext
  predicate retains both possible verdicts after one translation.
  `origin_output` exhibits the relation with the private parameter when the
  observed position is the origin.
  [Translations](RelationalCrypto/Models/Translation.lean)
- `trisection_stays_inside` proves that no finite stage of midpoint bisection
  puts the first trisection point on a bracket endpoint. The width test in
  `metered_localization` has a distinct stopping condition.
  [Bisection](RelationalCrypto/Bisection.lean) ·
  [Inspection count](RelationalCrypto/Models/SearchWork.lean)
- `opening_from_transition` identifies the intermediate point of a positive
  double swing from its two public ends and orientation. `anchor_determined`,
  `two_round_anchors`, and `block_determined` prove uniqueness under the stated
  triangle tests. `two_round_transcript` and `spanning_transcript` show these
  tests can hold together for each key. The latter uses three distinct nonces.
  The observer’s existing `reproduce_exact` constructs a point specified by
  three such distances.
  [Short chains](RelationalCrypto/Models/ShortChainObservations.lean) ·
  [Position construction](RelationalCrypto/Models/Communication.lean)
- `Realizes.certificate_resolution` and `fixed_resolution_cutoff` give the
  necessary resolution inequality and its eventual failure at fixed positive
  separation. [Fixed-depth tests](RelationalCrypto/Models/CircleTests.lean)
- `one_round_state_error` identifies the output distance for identical starting
  states. `one_round_error_le` bounds every driver and `generated_anchor_error`
  gives the exact supremum at the public base driver with noncentral
  constructible anchors. These are external metric results.
  [One-round anchor error](RelationalCrypto/Models/OneRoundAnchorError.lean)

Section 7 leaves open growing worst-case decision bounds at the specified access
grades and presentations, general nonce separation, generic anchor behavior, and
sharp anchor error beyond the first round.

## Correspondences with mathlib

| Target                       | Correspondence and proof status                                                                                                                                                                                                                                                                                                   |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Single-use secrecy and reuse | Verified by `single_iff_pretransitive` and `reuse_iff_pair_orbit` for the simultaneous action on ordered pairs. The Form 0 specialization is `formZero_transitive`; `unique_key` and `reused_iff` specialize translation compatibility to the generated plane. [Group action correspondence](RelationalCrypto/Compatibility.lean) |
| Sensitivity                  | `chain_lipschitz` uses mathlib’s `LipschitzWith` on the product of shortest-arc angle spaces. `chord_bound` transfers the same constant to chord distance by concavity of sine. `sharp_both_metrics` supplies the opposite supremum inequality.                                                                                   |

## Verification and handoff

From this directory, run `lake build +RelationalCrypto.Observer` to check the
observer constructions and `lake build` for the complete library. The observer
entry point checks that the model declarations stay outside its imports.
[Toolchain](lean-toolchain) · [Full library](RelationalCrypto.lean)

Use `#check` to inspect each theorem’s hypotheses and `#print axioms` to inspect
its Lean logical dependencies. For example, mathlib’s `Equiv.swapCore` uses
decidable equality and has no logical axiom dependencies. Its proof
`Equiv.swapCore_swapCore` uses `propext`, `Quot.sound`, and `Classical.choice`.
Form 0 inherits those proof dependencies through `Equiv.swap`.
[Form 0](RelationalCrypto/Mask.lean)

After each verified milestone, update the status here with its Lean declaration
and move **Where to resume** to the next outstanding proof.
