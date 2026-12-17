import ReasonProblem.Diagrams.SetContext

/-! Definite descriptions can be used as terms when their graphs are given by
formulas. Atomic equality, membership and universal tests on the members all
expand into the original language. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} {C : Context U} {x y : C.X → Obj U} {p : Obj U → Prop}

namespace Term

theorem eq (h : Term C x) (k : Term C y) : Says C (fun u => x u ≈ᵛ y u) := by
  have f : Says C (fun u => ∃ z, z ≈ᵛ x u ∧ z ≈ᵛ y u) :=
    Says.existsOne (Says.and h k)
  exact f.change (fun _ => ⟨fun ⟨_,a,b⟩ => a.symm.trans b,fun t => ⟨_,.refl _,t⟩⟩)

theorem mem (h : Term C x) (k : Term C y) : Says C (fun u => x u ∈ᵛ y u) := by
  have f : Says C (fun u => ∃ a, a ≈ᵛ x u ∧ ∃ b, b ≈ᵛ y u ∧ a ∈ᵛ b) := by
    apply Says.existsOne
    apply Says.and h
    apply Says.existsOne
    apply Says.and k.old
    exact ⟨.member (some none) none,fun _ => Iff.rfl⟩
  exact f.change (fun _ => ⟨fun ⟨_,a,_,b,t⟩ => t.change a b,
    fun t => ⟨_,.refl _,_,.refl _,t⟩⟩)

theorem subset (h : Term C x) (k : Term C y) : Says C (fun u => x u ⊆ᵛ y u) := by
  unfold Sub
  apply Says.forallAll
  exact ((here _).mem h.old).imp ((here _).mem k.old)

theorem byMembers (f : C.X → Obj U) (p : C.X → Obj U → Prop)
    (h : Says C.more (fun u => p u.1 u.2)) (e : ∀ u z, z ∈ᵛ f u ↔ p u z) :
    Term C f := by
  have d : Says C.more (fun u => ∀ t, t ∈ᵛ u.2 ↔ p u.1 t) := by
    obtain ⟨q,k⟩ := h
    have r : Says C.more.more (fun u => p u.1.1 u.2) := by
      let σ : Option C.V → Option (Option C.V) := place (fun i => some (some i)) none
      refine ⟨Coding.rename q σ,fun u => ?_⟩
      apply (Coding.renamed _ _ q σ _ (C.more.env (u.1.1,u.2)) _).trans
      · exact k _
      rintro (_|i) <;> rfl
    apply Says.forallAll
    exact ((here _).mem (here _).old).iff r
  exact d.change (fun u => ⟨fun g => ext fun t => (g t).trans (e _ t).symm,
    fun a t => (memEq (.refl _) a).trans (e _ t)⟩)

end Term

theorem Property.form (h : Property p) : FormulaFor p := h (Term.here _)

theorem equivalent {V : Type} {ρ δ : V → Obj U} (q : Formula V)
    (e : ∀ i, ρ i ≈ᵛ δ i) : Holds Equal Mem q ρ ↔ Holds Equal Mem q δ := by
  have lift {X : Type} {f g : X → Obj U} (e : ∀ i, f i ≈ᵛ g i) (x : Obj U) :
      ∀ i, place f x i ≈ᵛ place g x i := by
    rintro (_|i)
    · exact .refl _
    exact e i
  induction q with
  | equal i j => exact eqEq (e i) (e j)
  | member i j => exact memEq (e i) (e j)
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l e) (r e)
  | or _ _ l r => exact or_congr (l e) (r e)
  | imp _ _ l r => exact imp_congr (l e) (r e)
  | all _ l => exact forall_congr' fun t => l (lift e t)
  | ex _ l => exact exists_congr fun t => l (lift e t)

theorem FormulaFor.respects (h : FormulaFor p) {x y : Obj U} (e : x ≈ᵛ y) : p x ↔ p y := by
  obtain ⟨q,k⟩ := h
  apply (k ((),x)).symm.trans
  apply Iff.trans _ (k ((),y))
  apply equivalent
  rintro (_|i)
  · exact e
  exact .refl _

end Target

end ReasonProblem.Diagrams.Reflection
