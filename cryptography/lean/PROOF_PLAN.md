# Lean proof plan for Relational Foundations of Cryptography

Formalize the mathematical claims of the [paper](../relational_foundations_of_cryptography.md) in Lean. The central geometric claim is existential. An observer can follow a particular rule for ranking new differences and thereby generate a constructible Euclidean plane. A different choice of rankings can produce a different geometry.

## Where to resume

For Theorem 1(4) the observer creates each of the two tolerance endpoints. Axiom 3 distinguishes them and §2.1 places their difference above every self-pair.

**Scope decision, §4.3 public seeds.** A rule given only the comparisons among an equilateral frame and a fourth seed cannot reproduce every independently fixed ambient placement of that seed. Placing the seed one fifth or one third of the way along the base gives identical initial tables. The seed is closer to the origin in the first placement and to the midpoint in the second. Lean proves this in `PublicSeeds.no_table_only_rule`. The existential construction can choose its own placement under Axiom 5. The arbitrary-ambient-seed version can also be stated relative to a supplied placement. Clarify which guarantee the observer-side representation theorem should give before treating such placement information as input. [Seed comparison proof](RelationalCrypto/PublicSeeds.lean)

**Next geometric proof, §4.3.** Apply the verified quadratic root records to line and circle intersections and identify the reachable points with the constructible plane. Account for the initial public seeds in the claim that the generated domain agrees with classical constructibility from the same seeds. The three remaining geometry bridges are general intersection closure, betweenness on the resulting domain, and segment transport.

## Assumptions and corrections

- Start with the seven axioms in §2 of the paper and the approved coherence conditions in §2.1. Axiom 5 lets the observer choose the rankings of new differences while preserving all old comparisons. Axioms 6 and 7 cover variation and coupled variation.
- The user approved the existence of another observer who may lack knowledge of creations or differences known to the first. For a secrecy construction, exhibit the possible message–law pairings and each observer’s view, as the Form 0 proof does. Distinguish this choice of setup from a claim about every pair of observers.
- Fix errors in the paper as formalization reveals them, keeping edits local. Stop and ask the user before changing an axiom, introducing a new axiom, or relying on any additional assumption. In particular, the existing ambient Euclidean model in §4.3 is a conditional construction. Postulate B’s restriction on evaluation also needs explicit justification or approval before using it as a premise about observers.
- Use mathlib for proofs and for interpreting what the observer constructs. Track what the observer can actually create, compare, and compute. A conditional theorem can keep its stated hypotheses visible, as with Proposition 6’s error budget and snapping rule.

## Verified in Lean

| Scope | Result |
| --- | --- |
| §3, Proposition 1 | Form 0 decrypts exactly. Every candidate message is compatible with a single ciphertext, and the authorized view determines the world. Reusing the law reveals message equality. [Mask](RelationalCrypto/Mask.lean) |
| §2.1 and §4, Proposition 2 | The strict comparison and its ties give a total preorder on pairs. The ball definition yields the four elementary betweenness properties. Proposition 3’s order equivalence is proved **given** a transport witness on the ray. Establishing its existence and uniqueness in the generated plane remains open. [Betweenness](RelationalCrypto/Betweenness.lean) |
| §4, creation | Every finite coherent comparison table can be realized one creation at a time. Any distinct base admits a non-collinear equilateral seed. A three-point midpoint can lose betweenness after a fourth creation preserves all old comparisons. The equidifferent policy also gives a domain with no midpoint for distinct endpoints. [Creation](RelationalCrypto/Creation.lean) · [Countermodels](RelationalCrypto/Countermodel.lean) |
| §4, partial geometric constructions | Eudoxean comparison recovers equality of positive rational ratios. Finite mark records implement comparisons against the square root of a rational. The rational plane has equilateral triangles, reversible six-step hinge motion and refinable chords, but misses a specific circle–line intersection. [Eudoxus](RelationalCrypto/Eudoxus.lean) · [Root comparison](RelationalCrypto/RootComparison.lean) · [Rational plane](RelationalCrypto/RatioPlane.lean) · [Hinge](RelationalCrypto/Hinge.lean) |
| §4.3, first irrational intersection | `DiagonalIntersection.preserves_old`, `on_diagonal_segment`, and `on_unit_circle` verify the extension by the positive diagonal intersection using rational decisions on every pair of squared separations. [Diagonal intersection](RelationalCrypto/DiagonalIntersection.lean) |
| §4.4, ratio equivalence | `Eudoxus.archimedean_sameRatio_iff` identifies the all-multiples test with equality of positive ratios in any Archimedean ordered field. Applying this to arbitrary constructed lengths still depends on the representation theorem. [Eudoxus](RelationalCrypto/Eudoxus.lean) |
| §§3 and 6, compatibility | `single_iff_pretransitive` and `reuse_iff_pair_orbit` give the transitivity and pair-orbit correspondences. `formZero_reuse` proves completeness of the equality invariant. `unique_translation` and `translation_reuse` specialize the results to translations on an additive torsor. The latter still need to be identified with the paper’s synthetic Form I. [Compatibility](RelationalCrypto/Compatibility.lean) |
| §7.2, Proposition 6 | `Recovery.exact_run` and `reliable_recovery` prove the conditional round and inverse-chain conclusions for arbitrary per-round observations satisfying the stated margin and snapping conditions. [Recovery](RelationalCrypto/Recovery.lean) |
| §4.3, successive square roots | `adjoinValues` verifies all arithmetic and exact sign decisions on pairs of records after adjoining a positive square root, including redundant square roots. It can be iterated starting at the rationals. `roots_complete` verifies every real root of a nondegenerate quadratic, with zero, one, or two output records according to its discriminant. [Quadratic arithmetic](RelationalCrypto/QuadraticTower.lean) · [Root lists](RelationalCrypto/QuadraticRoots.lean) |
| §5.4, Theorem 1(4) | `fresh_endpoints_positive` derives positivity for two successive creations. On a represented Archimedean line, `doubling_brackets`, `width`, `contains`, and `localize` verify bracketing and the one-query-per-halving width bound for either monotone orientation. The witness-cost interpretation remains to be connected. [Bisection](RelationalCrypto/Bisection.lean) |

## Remaining paper proofs

| Section | Proof obligations |
| --- | --- |
| **§4.3. Generated plane and Proposition 3** | Give an observer-side creation rule and prove that the resulting domain has the stated two-dimensional Euclidean properties, including segment transport, plane incidence and parallelism, finite-output line and circle intersections, and Archimedean comparability. Prove the least generated domain is countable relative to the finite public seeds. Evaluate ball intersections over that domain and prove agreement with ambient betweenness. |
| **§4.4. Proportions** | Extend Eudoxean comparison to all positive constructed lengths, including incommensurable lengths. Prove agreement with the finite Thalesian parallel-line test and verify the homothety construction. |
| **§5. Time, information and collapse** | Relate the oscillator and witness ray to the number of elementary operations. Formalize access, transcripts, compatible instances, freshness, query charges, both secrecy regimes, and the Hiding-the-Difference Principle. Prove Theorem 1 and Corollary 1 with their stated reconstruction and bisection bounds. |
| **§6.1–2. Translation and folding** | Prove Form I’s single-use secrecy, uniqueness of the compatible translation, and displacement leakage under reuse (Theorem 2). Prove the ambiguity and information loss claimed for Form II’s folds. |
| **§6.3–4. Reversible ciphers** | Prove Lemmas 1–3 and Theorems 3–4 for the full chord swing and three-circle modulation. Check branch selection, exact inverses, the claimed evaluation schedule, the one- and two-round identities, the three-round chosen-inverse invariant and its violating bijection (Proposition 4), four-round non-affinity, and the stated nonce dependence. |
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

Run `lake build` from this directory with the version in [lean-toolchain](lean-toolchain). The [library entry point](RelationalCrypto.lean) imports the proof modules. Use `#print axioms` to audit the final statements and inspect their explicit hypotheses. After each verified milestone, update the status here with its Lean declaration and move **Where to resume** to the next outstanding proof.
