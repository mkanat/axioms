import ReasonProblem.Diagrams.AnArbitraryStockOfPoints

/-! An actual formula for one partial operation, with arbitrary parameters,
is enough. It only needs to work on operands which may be grouped. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw.Build Space

variable {V : Type} {r : Obj U → Obj U → Obj U → Prop}

def oneRule (h : Ternary r) : System U where
  seeds := empty
  labels := single empty
  run _ := r
  formula _ := h

theorem legalOmission (s : Sign) (f : Sign → Obj U) (O : Obj U) (h : Ternary r)
    (a : ∀ x y, Built s x → Built s y → ¬Space.Same s x y →
      ∀ z, r (f x) (f y) z ↔ z ≈ᵛ f (bracket x y)) (b : Obj U) :
    ∃ v, ¬v ∈ᵛ b ∧ ¬v ≈ᵛ O ∧ ∀ u, Built s u → ¬v ≈ᵛ f u :=
  (oneRule h).omitted s f O (fun x y k l d => ⟨_,pairLeft _ _,a x y k l d⟩) b

def atThree (φ : Formula (Option (Option (Option V)))) (σ : V → Obj U) (x y z : Obj U) :=
  Holds Equal Mem φ (place (place (place σ x) y) z)

omit [Fragment U] in
theorem threeFormula (φ : Formula (Option (Option (Option V)))) (σ : V → Obj U) :
    Ternary (atThree φ σ) := by
  intro C f g k l r t
  apply interprets
  rintro (_|(_|(_|i)))
  · exact t
  · exact r
  · exact l
  exact .param _

theorem noFormulaOnGroups (s : Sign) (f : Sign → Obj U) (O : Obj U)
    (φ : Formula (Option (Option (Option V)))) (σ : V → Obj U)
    (a : ∀ x y, Built s x → Built s y → ¬Space.Same s x y →
      ∀ z, atThree φ σ (f x) (f y) z ↔ z ≈ᵛ f (bracket x y)) (b : Obj U) :
    ¬∀ v, v ∈ᵛ b ∨ v ≈ᵛ O ∨ ∃ u, Built s u ∧ v ≈ᵛ f u := by
  obtain ⟨v,k,l,m⟩ := legalOmission s f O (threeFormula φ σ) a b
  intro h
  rcases h v with t|t|⟨u,w,e⟩
  · exact k t
  · exact l t
  exact m u w e

end Target.Generation

end ReasonProblem.Diagrams.Reflection
