import ReasonProblem.Diagrams.CheckPrinciples

/-! Compare a formula and its written sign at arbitrary assignments, including
both kinds of quantification. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

variable {N V : Type}

theorem termAt (p : Pattern N) (n : N → Sign) (ρ : Names)
    (σ : N → Sign) (k : ∀ i, ρ (n i) = σ i) :
    val ρ (p.write n) = p.value signs σ := by
  induction p with
  | var i => exact k i
  | lit s => exact (self_read s).symm
  | pair _ _ l r => exact congrArg₂ fork l r

theorem formulaAt (p : Sentence N V) (n : N → Sign) (v : V → Sign)
    (ρ : Names) (δ : Rows) (σ : N → Sign) (ε : V → Sign → Prop)
    (k : ∀ i, ρ (n i) = σ i) (g : ∀ i, (δ (v i)).val = ε i) :
    holds (p.write n v) ρ δ ↔ p.eval signs answers σ ε := by
  induction p generalizing ρ δ with
  | eq x y =>
    change val ρ (x.write n) = val ρ (y.write n) ↔ x.value signs σ = y.value signs σ
    rw [termAt x n ρ σ k,termAt y n ρ σ k]
  | bit i x =>
    change (δ (v i)).val (val ρ (x.write n)) ↔ ε i (x.value signs σ)
    rw [g,termAt x n ρ σ k]
  | absurd => exact Iff.rfl
  | and _ _ l r => exact and_congr (l _ _ _ _ _ _ k g) (r _ _ _ _ _ _ k g)
  | imp _ _ l r => exact imp_congr (l _ _ _ _ _ _ k g) (r _ _ _ _ _ _ k g)
  | allN p h =>
    apply forall_congr'
    intro x
    apply h (Ink.push n) v (add ρ x) δ (place σ x) ε _ g
    rintro (_|i)
    · rfl
    exact k i
  | allP p h =>
    have f (U : Row) := h n (Ink.push v) ρ (add δ U) σ (place ε U.val) k
      (by rintro (_|i); exact rfl; exact g i)
    exact ⟨fun u U c => (f ⟨U,c⟩).mp (u _),fun u U => (f U).mpr (u _ U.property)⟩

theorem input (p : Unary) (s : Sign) (ρ : Names) (δ : Rows) :
    holds (text p) (add ρ s) δ ↔ Says signs answers p s := by
  apply formulaAt
  · rintro (_|i)
    · rfl
    exact i.elim
  exact fun i => i.elim

theorem original (p : Unary) (s : Sign) :
    verifies (atInput p s) ↔ Says signs answers p s :=
  ⟨fun h => (input _ _ (fun _ => tip) (fun _ => noneAt)).mp
    (h (fun _ => tip) (fun _ => noneAt)),
   fun h ρ δ => (input _ _ ρ δ).mpr h⟩

end Raw

end ReasonProblem.Diagrams.Reflection
