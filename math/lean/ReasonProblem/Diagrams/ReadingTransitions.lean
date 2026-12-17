import ReasonProblem.Diagrams.EvolutionSentence

/-! Read the slots for the initial state, instruction, and two competing
responses. A rule is determinate if all valid responses have the same answers.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

namespace Specification

variable {N V X U : Type} (S : Specification N V) (ρ : N → Word) (δ : V → Sign)

theorem existsRow (em : ClassicalCases) (p : Sentence N (Option V)) :
    Means (someP p) ρ δ ↔ ∃ i, Means p ρ (place δ i) :=
  ⟨fun h => (em _).resolve_right fun k => h fun i g => k ⟨i,g⟩,
    fun ⟨i,g⟩ h => h i g⟩

theorem agreesAt (i j : V) :
    Means (agrees i j) ρ δ ↔ Agree (δ i) (δ j) :=
  forall_congr' fun _ => ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩

theorem upAt (x : Term N) (z : Word) :
    FiniteProof.replace (place ρ z) (up x) = FiniteProof.replace ρ x := by
  induction x with
  | var | lit => rfl
  | pair _ _ l r => exact congrArg₂ Pattern.pair l r

theorem sliceAt (r : V) (x : Term N) (i : V) :
    Means (slice r x i) ρ δ ↔ Slice (δ r) (FiniteProof.replace ρ x) (δ i) := by
  unfold slice Slice
  apply forall_congr'
  intro z
  have e : FiniteProof.replace (place ρ z) (up x) = FiniteProof.replace ρ x :=
    upAt ρ x z
  change ((Has (δ i) z → Has (δ r) (.pair (FiniteProof.replace (place ρ z) (up x)) z)) ∧
    (Has (δ r) (.pair (FiniteProof.replace (place ρ z) (up x)) z) → Has (δ i) z)) ↔ _
  rw [e]
  exact ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩

variable {ρ δ} {σ : X → Word} {ε : U → Sign} {f : N → X} {g : V → U}

theorem acceptsAt (l : ∀ n, σ (f n) = ρ n) (m : ∀ v, ε (g v) = δ v) (i : U) :
    Means (S.accepts f g i) σ ε ↔ Means S.valid ρ (place δ (ε i)) := by
  apply relettered _ _ _ l
  rintro (_|v)
  · exact rfl
  exact m v

theorem playsAt (l : ∀ n, σ (f n) = ρ n) (m : ∀ v, ε (g v) = δ v) (a : X) (i j : U) :
    Means (S.plays f g a i j) σ ε ↔
      Means S.step (place ρ (σ a)) (place (place δ (ε i)) (ε j)) := by
  apply relettered
  · rintro (_|n)
    · exact rfl
    exact l n
  rintro (_|_|v)
  · exact rfl
  · exact rfl
  exact m v

variable (ρ δ) (i : Sign)

theorem liveAt (em : ClassicalCases) : Means S.live ρ δ ↔
    ∀ a k, (S.read i ρ δ).valid k → ∃ j, (S.read i ρ δ).valid j ∧ (S.read i ρ δ).step a k j := by
  unfold live
  refine forall_congr' fun a => forall_congr' fun k => imp_congr ?_ ?_
  · exact S.acceptsAt (ρ := ρ) (δ := δ) (f := one) (g := one)
      (σ := place ρ a) (ε := place δ k) (fun _ => rfl) (fun _ => rfl) none
  apply (existsRow _ _ em _).trans
  exact exists_congr fun j => and_congr (S.acceptsAt (ρ := ρ) (δ := δ) (f := one) (g := two)
    (σ := place ρ a) (ε := place (place δ k) j) (fun _ => rfl) (fun _ => rfl) none) Iff.rfl

theorem determinedAt : Means S.determined ρ δ ↔ (S.read i ρ δ).Determined := by
  unfold determined Policy.Determined
  refine forall_congr' fun a => forall_congr' fun k => forall_congr' fun j => forall_congr' fun b => ?_
  let σ := place ρ a
  let ε := place (place (place δ k) j) b
  have u (w) := S.acceptsAt (ρ := ρ) (δ := δ) (σ := σ) (ε := ε) (f := one) (g := threeMore)
    (fun _ => rfl) (fun _ => rfl) w
  have v (w) := S.playsAt (ρ := ρ) (δ := δ) (σ := σ) (ε := ε) (f := one) (g := threeMore)
    (fun _ => rfl) (fun _ => rfl) none (two none) w
  exact imp_congr (u _) (imp_congr (u _) (imp_congr (u _)
    (imp_congr (v _) (imp_congr (v _) (agreesAt _ _ _ _)))))

end Specification

end Change

end ReasonProblem.Diagrams.Reflection
