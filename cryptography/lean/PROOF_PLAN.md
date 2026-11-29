# Lean proof plan for Relational Foundations of Cryptography

Formalize the mathematical claims of the [paper](../relational_foundations_of_cryptography.md) in Lean. The central geometric proof obligation is existential. Exhibit a rule the observer can use to rank new differences, and prove that following it generates a constructible Euclidean plane. Different choices of rankings can produce different geometries.

## When a claim counts as derived from the axioms

Cite axioms by the paper’s §2 numbering. The shared Lean file lists all seven, identifies their current formal representations, and provides direct decisions for strict order and equality of differences, and defines the ranking-preservation premise used by the observer proofs. [Shared observer axioms](../../lean/ObserverAxioms.lean)

Mark a paper claim **derived from the axioms** only when every operation the observer must perform and every premise about its capabilities traces back to the seven axioms and §2.1, directly or through earlier Lean proofs. For secrecy claims, identify each use of the approved private-observer setup. For a conditional theorem, record its hypotheses and prove they hold before applying it to a particular observer construction.

When transferring a result from a numerical model or mathlib to the observer, cite the Lean proof that the observer can construct the relevant objects and that its operations have the interpretation the result requires. Record any missing link as an open proof obligation. If a step requires a new assumption, stop immediately and present that step and the premise it needs to the user.

## Where to resume

**Starting point for §4.3.** The observer creates the points and chooses coherent comparisons. The equilateral seed establishes three distinct points with tied pairwise differences. The ruler, frame, and intersection constructions below supply a particular extension of those rankings. The fractions in `PublicSeeds.no_table_only_rule` are the analyst’s coordinates in two models. Its conclusion concerns reconstructing a previously specified placement from a comparison table. The existential construction can proceed by choosing its extensions. [Seed comparison proof](RelationalCrypto/PublicSeeds.lean)

**The ruler and bisection.** Starting with an origin, each mark requests one new endpoint. Cancelling marks ranks intervals. `Ruler.between_iff` proves agreement with inclusive order at every such stage, and `preserves_between` proves persistence under the next ruler creation. On an already created base, `Grid.divide_spec` interprets a division point specified by two nonempty mark records. `Grid.midpoint_geometry` verifies the unique midpoint in the current domain, including reuse of an existing midpoint. [Observer operations](RelationalCrypto/Observer/Ruler.lean) · [Ruler](RelationalCrypto/Models/Ruler.lean) · [Division and midpoint](RelationalCrypto/Models/RulerGrid.lean)

**Generated plane, §4.3.** Signed mark records extend the ruler to the equilateral frame. `Stage.fromGrid_preserves` and `Stage.third_geometry` verify the old rankings and the two tied arms. `Frame.marked_preserves` transfers both pair judgments to the intersection stages. Every successful intersection preserves all old rankings, including ties, and returns exactly its common points. `Frame.reachable_from_seed` proves that finite observer runs reach precisely the least classical intersection closure of the equilateral seed. `Frame.reachable_iff` proves the same correspondence for any realized starting frame. [Mark records](RelationalCrypto/Observer/RatioPlane.lean) · [Intersections](RelationalCrypto/Models/Intersections.lean) · [Finite runs and exact closure](RelationalCrypto/Models/GeneratedPlane.lean)

**Public setup seeds.** The observer can continue from any public points it has placed using these records. Every designated setup point in §4.3(3) gets its position by an observer construction. Ambient coordinates describe its resulting placement. As a separate check, matching a preassigned position from its initial table alone fails even for one additional seed, by `PublicSeeds.no_table_only_rule`. [Seed counterexample](RelationalCrypto/PublicSeeds.lean)

**Betweenness and transport.** `Frame.generated_countable` proves countability and `Frame.less_iff_dist` identifies the actual pair comparison with mathlib Euclidean distance. `Frame.between_decides` gives a finite test for Definition 1 over the entire reachable domain. `domain_between_iff` identifies it with mathlib's `Wbtw ℝ`. `order_transport_existsUnique` proves Proposition 3, and `Frame.transport_spec` returns the actual transport creation, including a zero-length segment. [Euclidean embedding](RelationalCrypto/Models/EuclideanPlane.lean) · [Betweenness and uniqueness](RelationalCrypto/Models/PlaneBetweenness.lean) · [Finite procedures](RelationalCrypto/Models/PlaneGeometry.lean)

**Proportions and scaling.** `Frame.copiesAlong_spec` verifies every successive created endpoint. `Frame.copies_exceed` proves that finitely many copies exceed any given distance. `Frame.eudoxus_iff` and `Frame.thales_iff` identify the finite tests with agreement of all equimultiple comparisons, including incommensurable segments. `Frame.homothety_spec` verifies scaling about a center on every input. The identification of the determinant test with Definition 1’s synthetic parallelism on the generated domain remains to be written. [Proportions](RelationalCrypto/Models/Proportions.lean)

**Communication boundary, §5.3.** `PresentedPoint.no_initial_view_rule` uses a sender who actually places the output in both histories. A receiver shown only the output and the equilateral frame obtains identical Axiom 3 and 4 answers up to its next creation. The ranking needed at the shared base midpoint differs. Specify the presentation or inter-observer coupling before claiming that the receiver can apply all the record-based procedures to a received ciphertext. The public setup clarification in §4.3 concerns points placed by construction and already holds in both histories. [Two actual presentations](RelationalCrypto/Models/PresentedPoint.lean)

**Next proofs.** After resolving that interface, connect general plane segments to bisection tolerances, finish the incidence and parallelism correspondences, and continue the time, cost, and cryptographic proofs below.

## Assumptions and corrections

- Start with the seven axioms in §2 of the paper and the approved coherence conditions in §2.1. Axiom 5 lets the observer choose the rankings of new differences while preserving all old comparisons. Axioms 6 and 7 cover variation and coupled variation.
- The user approved the existence of another observer who may lack knowledge of creations or differences known to the first. For a secrecy construction, exhibit the possible message–law pairings and each observer’s view, as the Form 0 proof does. Distinguish this choice of setup from a claim about every pair of observers.
- Fix errors in the paper as formalization reveals them, keeping edits local. Stop and ask the user before changing an axiom, introducing a new axiom, or relying on any additional assumption. The existing ambient Euclidean model in §4.3 is a conditional construction.
- Inspecting strict order or equality of two differences costs one tick per question. Identity already given by the creations costs zero difference inspections. Ciphertexts are presented configurations of creations. Letters in the paper belong to the notation. For lines, circles, and intersections, give an observer construction, verify its result, and count every inspection it performs. Apply this rule inside oracle calls. A lower bound quantifies over all deciding procedures permitted by the stated access grade.
- Use mathlib for proofs and for interpreting what the observer constructs. Track what the observer can actually create, compare, and compute. A conditional theorem can keep its stated hypotheses visible, as with Proposition 6’s error budget and snapping rule.

## Verified in Lean

### Observer constructions

Import `RelationalCrypto.Observer` for the constructions below. Its geometric operations take creation labels, comparisons of pairs, and finite records of marks. On the ruler, each mark extends the record by one created endpoint. [Observer entry point](RelationalCrypto/Observer.lean)

| Scope | Result |
| --- | --- |
| §2.1 and §4, Proposition 2 | Strict comparison and its ties give a total preorder on pairs. The ball definition yields the four elementary betweenness properties. Proposition 3’s abstract order equivalence holds given a transport witness on the ray. The generated-plane proof above supplies that witness. [Betweenness](RelationalCrypto/Betweenness.lean) |
| §§4 and 5.4, fresh creations | `equilateral_seed` creates a third vertex on a distinct base. `hinge_tip` creates a tip whose arm and chord tie specified old differences. Both preserve the old pair comparisons. For Theorem 1(4), `fresh_endpoints_positive` proves that the difference between two successively created tolerance endpoints exceeds self-difference. [Creation](RelationalCrypto/Observer/Creation.lean) |
| §§4.3–4.4, ruler | Each step explicitly creates a new endpoint. `old_answers` preserves all prior comparison decisions. The grid can also request a specified equal subdivision, midpoint, or outward doubling on existing points using list operations and identity tests. [Growing ruler](RelationalCrypto/Observer/Ruler.lean) · [Bisection procedure](RelationalCrypto/Observer/Bisection.lean) |
| §4.4, marks | `copies` repeats a block once per entry in a supplied list. `SameMarkRatio` specifies agreement of all equimultiple prefix comparisons. `belowRootMarks` performs a strict prefix test on copied blocks. Their arithmetic interpretations are listed below. [Marks](RelationalCrypto/Observer/Marks.lean) |
| §3, Proposition 1 | With Postulate E’s possible message–law pairings, Form 0 decrypts exactly. Every candidate message is compatible with a single ciphertext, and the authorized view determines the world. `formZero_reuse` proves that equality is exactly what reusing one law reveals about two messages. [Mask](RelationalCrypto/Mask.lean) · [Compatibility under reuse](RelationalCrypto/Observer/Compatibility.lean) |

### Model and interpretation theorems

Import `RelationalCrypto.Models` for the external arguments. A table size can index an induction, and coordinates can verify an algorithm once its inputs have a numerical interpretation. Using a coordinate operation in a proof from the axioms requires a corresponding observer construction and a proof that the two agree. [Models entry point](RelationalCrypto/Models.lean)

| Scope | Result |
| --- | --- |
| §4, finite tables and counterexamples | Induction over the labels of a supplied coherent table realizes it one creation at a time. A fourth creation can destroy an earlier midpoint’s betweenness while preserving every old pair comparison. In the equidifferent model, distinct endpoints have no midpoint. [Finite tables](RelationalCrypto/Creation.lean) · [Countermodels](RelationalCrypto/Countermodel.lean) |
| §4.3, rational coordinates | `value_record` verifies the encoding of a supplied rational as lists of marks. The rational plane has equilateral triangles, reversible six-step hinge motion, and refinable chords. One specified circle–line intersection lies outside it. [Ratio records and plane](RelationalCrypto/RatioPlane.lean) · [Hinge](RelationalCrypto/Hinge.lean) |
| §4.3, first irrational intersection | `preserves_old`, `on_diagonal_segment`, and `on_unit_circle` verify adjoining the positive diagonal intersection to the rational model. The sign decisions reduce to rational arithmetic. [Diagonal intersection](RelationalCrypto/DiagonalIntersection.lean) |
| §4.3, successive square roots | Starting with executable mark arithmetic or its rational model, `adjoinValues` verifies arithmetic and exact sign decisions after each positive square-root extension, including redundant radicals. `roots_complete` verifies the list of all real roots of a nondegenerate quadratic. [Quadratic arithmetic](RelationalCrypto/QuadraticTower.lean) · [Root lists](RelationalCrypto/QuadraticRoots.lean) |
| §4.4, ratio and root comparisons | For repeated copies of a common mark, `sameMarkRatio_iff` and `sameMarkRatio_iff_copies_eq` identify the equimultiple specification with rational equality and a finite test under their positivity hypotheses. `belowRootMarks_correct` and `belowRoot_correct` give the square-root interpretation. In an Archimedean ordered field, `archimedean_sameRatio_iff` identifies the all-multiples criterion with equality of positive ratios. Its application to arbitrary positive constructed segments is verified above by `Frame.eudoxus_iff`. [Eudoxus](RelationalCrypto/Eudoxus.lean) · [Root comparison](RelationalCrypto/RootComparison.lean) |
| §5.1, Definition 2 | `terminal_marker` proves that a finite ruler with enough ticks contains a unique endpoint for each finite record of charged operations. `duration_iff` proves that comparing endpoints by Definition 2 gives the strict order of their mark counts, including a run with no operations. [Ruler](RelationalCrypto/Models/Ruler.lean) |
| §5.4, Theorem 1(4) | `fresh_ratio_tolerance` creates both endpoints for any positive ratio of mark counts in the initial grid unit. `chosenQuery_correct` derives the side query for increasing and decreasing laws. `search_bound` bounds outward probes and `search_and_localize` verifies the executable search followed by halving on the ruler. `run_localizes` gives containment, strict tolerance, and the least halving count for this procedure. `bisect_localizes` also handles an incommensurable tolerance given an ordinal test that represents it and persists under refinement. `scheduled_query_ticks` gives the oracle contribution when every query executes the same record of inspections. The embedding of the ruler in the full plane remains open. [Bisection](RelationalCrypto/Bisection.lean) |

### Cryptographic correspondences and conditional results

| Scope | Result |
| --- | --- |
| §§3 and 6, compatibility | `single_iff_pretransitive` and `reuse_iff_pair_orbit` give the transitivity and pair-orbit correspondences. `unique_translation` and `translation_reuse` specialize the results to translations on an additive torsor. The latter still need to be identified with the paper’s synthetic Form I. [Compatibility](RelationalCrypto/Compatibility.lean) |
| §§3.2 and 5.3, Form 0 reuse | `reused_equality_from_identity` derives plaintext equality from the observed equality of the outputs, with an empty difference-inspection record. `reused_equality_one_inspection` verifies an alternative procedure that compares the output difference to self-difference. The first-question lower bound applies only to a decision tree that receives no input-dependent information before a question. [Form 0 costs](RelationalCrypto/EvaluationCost.lean) |
| §§5.1 and 6.3, inspection costs | `inspection_duration` relates records of primitive inspections to Definition 2 on the ruler. `checkCongruence_spec` verifies that a direct tie test records exactly one equality inspection for either answer, including circle membership of a held point. For the high-level signed swing, `swing_instructions` and `round_instructions` count 14 listed instructions per swing and 28 per double swing. `swing_explicit_inspections` shows that each branch explicitly compares two differences once, at branch selection. Full inspection costs, their dependence on the input and law, and correctness of the observer implementation remain open. [Evaluation costs](RelationalCrypto/EvaluationCost.lean) |
| §7.2, Proposition 6 | `exact_run` and `reliable_recovery` prove the round and inverse-chain conclusions for observations satisfying the stated margin and snapping conditions. [Recovery](RelationalCrypto/Recovery.lean) |

## Remaining paper proofs

| Section | Proof obligations |
| --- | --- |
| **§4.3. Generated plane and Proposition 3** | Prove that the verified creation rule gives the remaining two-dimensional Euclidean properties, including plane incidence and parallelism, Archimedean comparability by repeated transport, and the remaining Tarski rules. |
| **§4.4. Proportions** | Identify the verified determinant test with the paper’s definition of parallelism through incidence. Connect the parallel-line intersection construction of homothety with the verified scaling rule. |
| **§5. Time, information and collapse** | Connect each primitive inspection to a complete oscillator cycle and the next created marker on the witness ruler. Formalize access, transcripts, compatible instances, freshness, query charges, both secrecy regimes, and the Hiding-the-Difference Principle. Prove Theorem 1 and Corollary 1 with their stated reconstruction and bisection bounds. |
| **§6.1–2. Translation and folding** | Prove Form I’s single-use secrecy, uniqueness of the compatible translation, and displacement leakage under reuse (Theorem 2). Prove the ambiguity and information loss claimed for Form II’s folds. |
| **§6.3–4. Reversible ciphers** | Prove Lemmas 1–3 and Theorems 3–4 for the full chord swing and three-circle modulation. Check branch selection, exact inverses, geometric correctness and full inspection cost of the evaluation schedule, the one- and two-round identities, the three-round chosen-inverse invariant and its violating bijection (Proposition 4), four-round non-affinity, and the stated nonce dependence. |
| **§7. Precision and recovery** | Prove the sharp fixed-depth Lipschitz bound and joint state-and-anchor bound (Proposition 5 and Corollary 2), reciprocal principal stretch (Theorem 5), and antipodal collapse along one bounded-margin sequence (Theorem 6). Proposition 6’s conditional induction is verified above. |

Section 8 identifies open research questions, including a non-trivial bounded-work lower bound for reusable ciphers and Form IV nonce unlinkability. The exact inverses, structural invariants, and evaluation costs above do not settle those questions.

## Correspondences with mathlib

| Target | Equivalence to establish |
| --- | --- |
| Constructible plane | After fixing a frame and unit, embed the observer’s generated plane in `EuclideanSpace ℝ (Fin 2)`. Prove that its image is exactly the compass-and-straightedge constructible points from the same public seeds, and that strict comparison of pairs agrees in both directions with comparison of Euclidean distances. |
| Betweenness and midpoint | On the generated plane, prove the singleton ball intersection definition equivalent to `Wbtw ℝ` on the embedded points. Use `dist_add_dist_eq_iff` and identify the constructed midpoint with `midpoint ℝ`. |
| Eudoxean ratios | Prove that matching all comparisons of positive integer multiples is equivalent to equality of the represented ratios. Mathlib’s `eq_of_forall_rat_lt_iff_lt` supplies the rational comparison criterion once Archimedean comparability is established. |
| Single-use secrecy and reuse | For a group of allowed laws acting on a common space with all message–law pairings initially possible, identify single-use compatibility with `MulAction.IsPretransitive`. Under reuse, prove that two candidate messages fit two observed ciphertexts exactly when the ordered pairs lie in the same orbit under simultaneous application of one law. Specialize to Form 0 and to Form I translations. |
| Sensitivity | Express the forward and inverse bounds as `LipschitzWith` for each metric in Proposition 5 via `lipschitzWith_iff_dist_le_mul`. Prove the particular constant and its sharpness for the paper’s maps. |

## Verification and handoff

From this directory, run `lake build +RelationalCrypto.Observer` to check the observer constructions and `lake build` for the complete library. The observer entry point checks that the model declarations stay outside its imports. [Toolchain](lean-toolchain) · [Full library](RelationalCrypto.lean)

Use `#check` to inspect each theorem’s hypotheses and `#print axioms` to inspect its Lean logical dependencies. For example, mathlib’s `Equiv.swapCore` uses decidable equality and has no logical axiom dependencies. Its proof `Equiv.swapCore_swapCore` uses `propext`, `Quot.sound`, and `Classical.choice`. Form 0 inherits those proof dependencies through `Equiv.swap`. [Form 0](RelationalCrypto/Mask.lean)

After each verified milestone, update the status here with its Lean declaration and move **Where to resume** to the next outstanding proof.
