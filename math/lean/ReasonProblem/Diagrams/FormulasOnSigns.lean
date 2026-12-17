import ReasonProblem.Diagrams.NoMembershipReader

/-! Any first-order formula of membership and equality at two variable places
with arbitrary fixed parameters is a relation of the kind excluded above. This
includes unbounded quantifiers over the interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {V : Type} {C : Context U}

omit [Fragment U] in
theorem interprets (p : Formula V) (σ : C.X → V → Obj U)
    (t : ∀ i, Term C (fun w => σ w i)) : Says C (fun w => Holds Equal Mem p (σ w)) := by
  induction p generalizing C with
  | equal i j => exact (t i).eq (t j)
  | member i j => exact (t i).mem (t j)
  | bot => exact .falsehood _
  | and _ _ l r => exact (l _ t).and (r _ t)
  | or _ _ l r => exact (l _ t).or (r _ t)
  | imp _ _ l r => exact (l _ t).imp (r _ t)
  | all p k | ex p k =>
    have h : ∀ i, Term C.more (fun w => place (σ w.1) w.2 i) := by
      rintro (_|i)
      · exact .here _
      exact (t i).old
    have v := k (C := C.more) (fun w => place (σ w.1) w.2) h
    first | exact Says.forallAll v | exact Says.existsOne v

def atTwo (p : Formula (Option (Option V))) (σ : V → Obj U) (a b : Obj U) :=
  Holds Equal Mem p (place (place σ a) b)

omit [Fragment U] in
theorem atTwoFormula (p : Formula (Option (Option V))) (σ : V → Obj U) :
    Relation (atTwo p σ) := by
  intro C a b h k
  apply interprets
  rintro (_|(_|i))
  · exact k
  · exact h
  exact .param _

theorem noFormula (K : Carrier U) (f : Sign → Obj U) (c : Covers f)
    (p : Formula (Option (Option V))) (σ : V → Obj U) :
    ¬∀ i j, Holds Equal Mem p (place (place σ (K.literal i)) (K.literal j)) ↔ f i ∈ᵛ f j :=
  noReader K f c _ (atTwoFormula p σ)

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
