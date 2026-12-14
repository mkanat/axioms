import Mathlib.Order.Defs.Unbundled

/-!
# The seven observer axioms

The statements follow §2 of [Relational Foundations of Space](../space/archived/relational_foundations_of_space.md) (Axioms 1–5) and §2.2 of [Relational Foundations of Observable Time](../time/relational_foundations_of_observable_time.md) (Axioms 6–7).
The notes identify how each axiom enters the current proofs.

* **Axiom 1 (Pre-Geometric Ground).** 𝒪 possesses no background space, energy, mass,
  or metric time. The type `P` in the observer interface carries only the structure
  supplied by each theorem.
* **Axiom 2 (Creation).** 𝒪 can posit entities, forming a nonempty domain of creations
  𝒫 permitting more than one entity. No uncreated entities are assumed to exist in
  advance of 𝒪's constructions. One creation extends `P` to `Option P`, with
  `some a` naming an existing entity and `none` naming the fresh one.
* **Axiom 3 (Distinguishability).** Every creation is distinct from every other creation.
  Given a, b ∈ 𝒫, 𝒪 can know whether a and b are the same creation (a = b) or
  different creations (a ≠ b).
  Lean expresses the decision as `DecidableEq P`. The distinctness of the new label
  follows from the constructors of `Option`.
* **Axiom 4 (Comparative Dissimilarity).** For any two distinct pairs of creations
  (a, b) and (c, d), 𝒪 can decide whether a and b are strictly less different from
  each other than c and d are, written (a, b) ≺ (c, d). 𝒪 can also directly decide
  whether the two differences are equal, written ab ≡ cd. The pairs may share a
  creation. For example, ab and bc are distinct pairs, and may be compared, while
  ab and ba are the same pair, and may not be compared.
  `Comparison.decidableLt` and `Comparison.decidableCongruent` supply the two
  decisions on ordered pairs (extended via `order` and `reverse` so identical
  pairs tie).
* **Axiom 5 (Dissimilarity at Creation).** When creating an entity, 𝒪 chooses how
  each new pairwise difference ranks among all old and new differences, allowing
  ties and preserving the order among the old differences. A construction supplies
  the new `Comparison` and proves `Comparison.PreservesRanking` for the old labels.
* **Axiom 6 (Variation).** 𝒪 can change the difference between two creations.
  Form 0 quantifies over two possible input creations. Selecting an input does
  not vary their mutual difference. A general operation for varying a difference
  between existing creations remains to be formalized.
* **Axiom 7 (Rule-governed creation and variation).** The observer 𝒪 can set a rule
  for its own actions under which a specified change in the difference between two
  creations automatically causes 𝒪 to create a new entity or to vary the difference
  between two creations as the rule specifies.
  `RelationalTime.Clock.ReturnMarkers.respond` illustrates creation on entering a
  relationally specified hand stop. `RelationalTime.Clock.Persistent.heldPoint`
  specifies the held difference for the witness motion. Each construction gives
  its own rule and verifies its action on the creations involved.

Section 2.1 gives the coherence conditions on comparisons read under Axiom 4 and
chosen under Axiom 5. They are fields of `Comparison` below.
-/

namespace ObserverAxioms

/-- Two entries tie when neither is strictly below the other (§2.1). -/
def Tied {α : Type*} (r : α → α → Prop) (p q : α) : Prop := ¬ r p q ∧ ¬ r q p

/-- The pair comparisons available at one stage (Axiom 4 and §2.1). -/
structure Comparison (P : Type*) where
  /-- Strict comparative dissimilarity (Axiom 4). -/
  lt : P × P → P × P → Prop
  /-- The observer can decide this comparison (Axiom 4). -/
  decidableLt : DecidableRel lt
  /-- Direct equality of differences (Axiom 4), with the meaning specified in §2.1. -/
  decidableCongruent : DecidableRel (Tied lt)
  /-- Strict order with transitive incomparability (§2.1, conditions 1 and 2). -/
  order : IsStrictWeakOrder (P × P) lt
  /-- Exchanging the endpoints preserves the difference (§2.1, condition 3). -/
  reverse (a b : P) : Tied lt (a, b) (b, a)
  /-- All self-pairs tie (§2.1, condition 4). -/
  diagonal (a b : P) : Tied lt (a, a) (b, b)
  /-- Distinct creations differ more than a creation differs from itself (§2.1, condition 4). -/
  positive {a b : P} : a ≠ b → lt (a, a) (a, b)

abbrev Comparison.Congruent {P : Type*} (C : Comparison P) := Tied C.lt

/-- The old comparisons agree in both directions after creation (Axiom 5).
This also preserves ties, which are defined by the two strict comparisons. -/
def Comparison.PreservesRanking {P Q : Type*} (after : Comparison Q) (before : Comparison P)
    (old : P → Q) : Prop :=
  ∀ a b c d, after.lt (old a, old b) (old c, old d) ↔ before.lt (a, b) (c, d)

/-- A creation that preserves the old rankings preserves equality of old differences. -/
theorem Comparison.PreservesRanking.congruent {P Q : Type*} {after : Comparison Q}
    {before : Comparison P} {old : P → Q} (h : after.PreservesRanking before old)
    (a b c d : P) :
    after.Congruent (old a, old b) (old c, old d) ↔ before.Congruent (a, b) (c, d) := by
  simp only [Congruent, Tied, h a b c d, h c d a b]

end ObserverAxioms
