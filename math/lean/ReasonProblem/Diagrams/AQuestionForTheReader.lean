import ReasonProblem.Diagrams.WhatANameDenotes

/-! Use Separation on a single formula about batches and searches. The formula
has an existential and a universal requirement in the same batch. Merely
searching for one negative result would not suffice. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Reader

variable (R : Reader K) {s t : Obj U}

def denies (s : Obj U) :=
  ∃ d, Batch K d ∧ (∃ x, R.Run d s x) ∧ ∀ x, R.Run d s x → ¬R.test x s

theorem deniesFormula : Property R.denies := by
  intro C x h
  unfold denies
  apply Says.existsOne
  apply Says.and (batchFormula K (.here _))
  have d := (Term.here C).old
  have a := h.old.old
  have b := Term.here C.more
  have v := R.runFormula d a b
  apply Says.and
  · exact Says.existsOne v
  exact Says.forallAll (v.imp (R.formula b a).not)

def includeNode (t : Obj U) := ∃ s, s ∈ᵛ K.signs ∧ t ≈ᵛ node s ∧ R.denies s

theorem nodeFormula : Property R.includeNode := by
  intro C t h
  unfold includeNode
  apply Says.existsOne
  have s := Term.here C
  exact (s.mem (.param _)).and ((h.old.eq (nodeTerm s)).and (R.deniesFormula s))

def diagonal :=
  cut (wider (wider K.signs)) R.includeNode (Property.form R.nodeFormula)

variable {R}
theorem diagonalAt (h : s ∈ᵛ K.signs) : node s ∈ᵛ R.diagonal ↔ R.denies s := by
  apply cutAt.trans
  refine ⟨?_,fun t => ⟨nodeIn h,s,h,.refl _,t⟩⟩
  rintro ⟨_,x,_,e,t⟩
  exact ((Property.form R.deniesFormula).respects (nodeInj e)).mpr t

end Reader

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
