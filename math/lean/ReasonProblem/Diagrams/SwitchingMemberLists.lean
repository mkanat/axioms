import ReasonProblem.Diagrams.ReplacementWithParameters

/-! Change just the right argument of membership by an expressible
involution. The old and new objects have the same equality. Both membership
and ordinary formula evaluation in the new structure are definable in the old. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

structure Exchange (U : Universe) where
  turn : Obj U → Obj U
  again : ∀ x, turn (turn x) ≈ᵛ x
  term : ∀ {C : Context U} {f : C.X → Obj U}, Term C f → Term C (fun w => turn (f w))

namespace Exchange

variable {U : Universe} {V : Type} {C : Context U} (J : Exchange U) {a b x y : Obj U}

def Graph (x y : Obj U) := y ≈ᵛ J.turn x

theorem graph : Relation J.Graph := fun u v => v.eq (J.term u)

theorem congr (e : x ≈ᵛ y) : J.turn x ≈ᵛ J.turn y :=
  (Relation.respects J.graph e (.refl _)).mp (Equal.refl _)

theorem injective (e : J.turn x ≈ᵛ J.turn y) : x ≈ᵛ y :=
  (J.again x).symm.trans ((J.congr e).trans (J.again y))

def inside (x y : Obj U) := x ∈ᵛ J.turn y

theorem member : Relation J.inside := fun u v => u.mem (J.term v)

theorem agree (u : a ≈ᵛ x) (v : b ≈ᵛ y) : J.inside a b ↔ J.inside x y :=
  memEq u (J.congr v)

theorem back : J.inside x (J.turn y) ↔ x ∈ᵛ y :=
  memEq (.refl _) (J.again _)

theorem extension (e : ∀ t, J.inside t x ↔ J.inside t y) : x ≈ᵛ y :=
  J.injective (ext e)

theorem express (p : Formula V) (σ : C.X → V → Obj U) (t : ∀ i, Term C (fun w => σ w i)) :
    Says C (fun w => Holds Equal J.inside p (σ w)) := by
  induction p generalizing C with
  | equal i j => exact (t i).eq (t j)
  | member i j => exact J.member (t i) (t j)
  | bot => exact .falsehood _
  | and _ _ l r => exact (l _ t).and (r _ t)
  | or _ _ l r => exact (l _ t).or (r _ t)
  | imp _ _ l r => exact (l _ t).imp (r _ t)
  | all _ k | ex _ k =>
    have h : ∀ i, Term C.more (fun w => place (σ w.1) w.2 i) := by
      rintro (_|i)
      · exact .here _
      exact (t i).old
    have v := k (C := C.more) (fun w => place (σ w.1) w.2) h
    first | exact Says.forallAll v | exact Says.existsOne v

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
