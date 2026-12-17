import ReasonProblem.Diagrams.BranchRecovery

/-! The interpreted signs form the least bracket-closed subset of the bound
containing the blank. Its induction theorem requires a first-order defining
formula for the property. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def Closed (K : Carrier U) (d : Obj U) :=
  empty ∈ᵛ d ∧ ∀ a b, a ∈ᵛ d → b ∈ᵛ d → K.bracket a b ∈ᵛ d

def Generated (K : Carrier U) (x : Obj U) := ∀ d, K.Closed d → x ∈ᵛ d

theorem closedFormula (K : Carrier U) : Property K.Closed := by
  intro C d h
  unfold Closed
  apply Says.and ((Term.param _).mem h)
  apply Says.forallAll
  apply Says.forallAll
  have x := (Term.here C).old
  have y := Term.here C.more
  have z := h.old.old
  exact (x.mem z).imp ((y.mem z).imp ((K.bracketTerm x y).mem z))

theorem generatedFormula (K : Carrier U) : Property K.Generated := by
  intro C x h
  unfold Generated
  apply Says.forallAll
  exact (K.closedFormula (.here _)).imp (h.old.mem (.here _))

def signs (K : Carrier U) := cut K.bounds K.Generated (Property.form K.generatedFormula)

theorem blank (K : Carrier U) : empty ∈ᵛ K.signs :=
  cutAt.mpr ⟨K.blankIn,fun _ u => u.1⟩

variable {a b x y : Obj U}
theorem bounded (u : x ∈ᵛ K.signs) : x ∈ᵛ K.bounds := (cutAt.mp u).1

theorem joined (u : x ∈ᵛ K.signs) (v : y ∈ᵛ K.signs) :
    K.bracket x y ∈ᵛ K.signs :=
  cutAt.mpr ⟨K.bracketIn x y,
    fun d h => h.2 x y ((cutAt.mp u).2 d h) ((cutAt.mp v).2 d h)⟩

theorem parts (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs)
    (i : a ∈ᵛ K.signs) (j : b ∈ᵛ K.signs)
    (t : K.bracket x y ≈ᵛ K.bracket a b) : x ≈ᵛ a ∧ y ≈ᵛ b :=
  ⟨leftPart (bounded l) (bounded i) t,rightPart (bounded r) (bounded j) t⟩

theorem induction (K : Carrier U) {P : Obj U → Prop} (formula : FormulaFor P)
    (z : P empty) (step : ∀ x y, x ∈ᵛ K.signs → y ∈ᵛ K.signs →
      P x → P y → P (K.bracket x y)) (a : Obj U) (h : a ∈ᵛ K.signs) : P a := by
  let d := cut K.signs P formula
  have k : K.Closed d := by
    refine ⟨cutAt.mpr ⟨K.blank,z⟩,?_⟩
    intro x y p q
    obtain ⟨l,u⟩ := cutAt.mp p
    obtain ⟨r,v⟩ := cutAt.mp q
    exact cutAt.mpr ⟨joined l r,step x y l r u v⟩
  exact (cutAt.mp ((cutAt.mp h).2 d k)).2

def Shape (K : Carrier U) (x : Obj U) :=
  x ≈ᵛ empty ∨ ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ x ≈ᵛ K.bracket a b

theorem shapeFormula (K : Carrier U) : Property K.Shape := by
  intro C x h
  unfold Shape
  apply Says.or (h.eq (.param _))
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old
  have b := Term.here C.more
  exact (a.mem (.param _)).and ((b.mem (.param _)).and (h.old.old.eq (K.bracketTerm a b)))

theorem shape (h : x ∈ᵛ K.signs) : K.Shape x :=
  K.induction (Property.form K.shapeFormula) (.inl (.refl _))
    (fun a b l r _ _ => .inr ⟨a,b,l,r,.refl _⟩) x h

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
