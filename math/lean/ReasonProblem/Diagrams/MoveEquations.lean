import ReasonProblem.Diagrams.MovingSlots

/-! The substitution relations satisfy the identity, weakening, supply and
binding clauses at arbitrary internal codes. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Supply
variable {Y s ρ σ : Obj U} (A : K.Supply Y)

theorem moveAt (t : s ∈ᵛ K.signs) (i : ρ ∈ᵛ functions K.signs Y)
    (j : σ ∈ᵛ functions K.signs Y) :
    A.move s ρ σ ↔ A.Shift s A.shiftStep.table ρ σ := A.shiftStep.atPair t i j

theorem keep (i : ρ ∈ᵛ functions K.signs Y) (j : σ ∈ᵛ functions K.signs Y) :
    A.move empty ρ σ ↔ ρ ≈ᵛ σ := by
  apply (A.moveAt K.blank i j).trans
  apply omitRight _ (denyBoth blankOne (denyBoth blankOne blankOne))
  exact ⟨And.right,fun h => ⟨.refl _,h⟩⟩

theorem dropAtom {t : Sign} {p : Prop} :
    ¬(K.tag t s ≈ᵛ empty ∧ p) := fun h => K.apart _ _ h.1

theorem skip (i : ρ ∈ᵛ functions K.signs Y) (j : σ ∈ᵛ functions K.signs Y) :
    A.move (K.tag Ink.name empty) ρ σ ↔ Skip K Y ρ σ := by
  apply (A.moveAt (tagged _ K.blank) i j).trans
  apply omitLeft dropAtom
  apply omitRight
  · apply oneAt K.blank
    exact skipFormula K Y (.param _) (.param _)
  exact denyBoth (wrongOne K.blank (fun e => equalDepth e))
    (wrongOne K.blank (fun e => equalDepth e))

theorem give (i : ρ ∈ᵛ functions K.signs Y) (j : σ ∈ᵛ functions K.signs Y)
    (u : s ∈ᵛ K.signs) :
    A.move (K.tag Ink.literal s) ρ σ ↔ σ ≈ᵛ K.bind Y ρ (A.value ρ s) := by
  apply (A.moveAt (tagged _ u) i j).trans
  apply omitLeft dropAtom
  apply omitLeft (wrongOne u (by intro e; exact equalDepth e))
  apply omitRight _ (wrongOne u (by intro e; exact equalDepth e))
  apply oneAt u
  exact (Term.param _).eq (K.bindTerm Y (.param _) (A.term (.param _) (.here _)))

theorem lift (i : ρ ∈ᵛ functions K.signs Y) (j : σ ∈ᵛ functions K.signs Y)
    (u : s ∈ᵛ K.signs) :
    A.move (K.tag Ink.pair s) ρ σ ↔ Lift K Y A.shiftStep.table s ρ σ := by
  apply (A.moveAt (tagged _ u) i j).trans
  apply omitLeft dropAtom
  apply omitLeft (wrongOne u (by intro e; exact equalDepth e))
  apply omitLeft (wrongOne u (by intro e; exact equalDepth e))
  apply oneAt u
  exact liftFormula K Y (.param _) (.here _) (.param _) (.param _)

theorem liftIn {x : Obj U} (i : ρ ∈ᵛ functions K.signs Y) (j : σ ∈ᵛ functions K.signs Y)
    (u : s ∈ᵛ K.signs) (t : x ∈ᵛ Y) (k : A.move s ρ σ) :
    A.move (K.tag Ink.pair s) (K.bind Y ρ x) (K.bind Y σ x) :=
  (A.lift (bindIn i t) (bindIn j t) u).mpr
    ⟨ρ,σ,x,i,j,t,.refl _,.refl _,k⟩

end Supply

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
